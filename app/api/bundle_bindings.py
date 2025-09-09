from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from .. import models, schemas, security
from ..database import get_db

router = APIRouter()

@router.get("/unlinked", response_model=List[schemas.BundleBinding])
async def get_unlinked_bindings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """LINKED_ATがNULLのバンドルバインディングを全て取得"""
    bindings = db.query(models.BundleBinding).filter(models.BundleBinding.linked_at.is_(None)).all()
    return bindings

@router.get("/used", response_model=List[schemas.BundleBinding])
async def get_used_bindings(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """IS_USEDがNULLでないバンドルバインディングを全て取得"""
    bindings = db.query(models.BundleBinding).filter(models.BundleBinding.is_used.isnot(None)).all()
    return bindings

@router.post("/update-used", response_model=schemas.ResponseMessage)
async def update_used_bindings(
    bindings: List[schemas.BundleBindingUpdate],
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """クライアントからIS_USEDとLINKED_ATを設定してバンドルバインディングを更新"""
    updated_count = 0
    for binding_data in bindings:
        db_binding = db.query(models.BundleBinding).filter(
            (models.BundleBinding.bundle_id == binding_data.bundle_id) &
            (models.BundleBinding.component_id == binding_data.component_id)
        ).first()
        
        if db_binding:
            if binding_data.is_used is not None:
                db_binding.is_used = binding_data.is_used
            if binding_data.linked_at is not None:
                db_binding.linked_at = binding_data.linked_at
            updated_count += 1
    
    db.commit()
    return {"detail": f"{updated_count}件のバンドルバインディングを更新しました"}

@router.get("/", response_model=List[schemas.BundleBinding])
async def get_bundle_bindings(
    bundle_id: Optional[int] = None,
    component_id: Optional[int] = None,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """オプションフィルタリング付きでバンドルバインディングを取得"""
    query = db.query(models.BundleBinding)
    
    if bundle_id is not None:
        query = query.filter(models.BundleBinding.bundle_id == bundle_id)
    if component_id is not None:
        query = query.filter(models.BundleBinding.component_id == component_id)
    
    return query.all()

@router.post("/", response_model=schemas.BundleBinding, status_code=status.HTTP_201_CREATED)
async def create_bundle_binding(
    binding: schemas.BundleBindingCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """新しいバンドルバインディングを作成"""
    # バンドルの存在確認
    bundle = db.query(models.Bundle).filter(models.Bundle.id == binding.bundle_id).first()
    if not bundle:
        raise HTTPException(status_code=400, detail="バンドルが見つかりません")
    
    # コンポーネントの存在確認
    component = db.query(models.Component).filter(models.Component.id == binding.component_id).first()
    if not component:
        raise HTTPException(status_code=400, detail="コンポーネントが見つかりません")
    
    # 既存のバインディングの確認
    existing_binding = db.query(models.BundleBinding).filter(
        (models.BundleBinding.bundle_id == binding.bundle_id) &
        (models.BundleBinding.component_id == binding.component_id)
    ).first()
    
    if existing_binding:
        raise HTTPException(status_code=400, detail="バインディングは既に存在します")
    
    db_binding = models.BundleBinding(**binding.dict())
    db.add(db_binding)
    db.commit()
    db.refresh(db_binding)
    return db_binding

@router.put("/{binding_id}", response_model=schemas.BundleBinding)
async def update_bundle_binding(
    binding_id: int,
    binding: schemas.BundleBindingUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """バンドルバインディングを更新"""
    db_binding = db.query(models.BundleBinding).filter(models.BundleBinding.id == binding_id).first()
    if not db_binding:
        raise HTTPException(status_code=404, detail="バンドルバインディングが見つかりません")
    
    update_data = binding.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_binding, key, value)
    
    db.add(db_binding)
    db.commit()
    db.refresh(db_binding)
    return db_binding

@router.delete("/{binding_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_bundle_binding(
    binding_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """バンドルバインディングを削除"""
    db_binding = db.query(models.BundleBinding).filter(models.BundleBinding.id == binding_id).first()
    if not db_binding:
        raise HTTPException(status_code=404, detail="バンドルバインディングが見つかりません")
    
    db.delete(db_binding)
    db.commit()
    return None
