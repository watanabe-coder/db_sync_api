from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas, security
from ..database import get_db

router = APIRouter()

@router.get("/unused", response_model=List[schemas.Bundle])
async def get_unused_bundles(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """IS_USED='N'のバンドルを全て取得"""
    bundles = db.query(models.Bundle).filter(models.Bundle.is_used == 'N').all()
    return bundles

@router.get("/used", response_model=List[schemas.Bundle])
async def get_used_bundles(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """IS_USED='Y'のバンドルを全て取得"""
    bundles = db.query(models.Bundle).filter(models.Bundle.is_used == 'Y').all()
    return bundles

@router.post("/update-used", response_model=schemas.ResponseMessage)
async def update_used_bundles(
    bundles: List[schemas.BundleUpdate],
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """クライアントからIS_USED='Y'のバンドルを更新"""
    updated_count = 0
    for bundle_data in bundles:
        db_bundle = db.query(models.Bundle).filter(models.Bundle.id == bundle_data.id).first()
        if db_bundle:
            db_bundle.is_used = 'Y'
            updated_count += 1
    
    db.commit()
    return {"detail": f"{updated_count}件のバンドルを更新しました"}

@router.get("/{bundle_id}", response_model=schemas.Bundle)
async def get_bundle(
    bundle_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """IDで特定のバンドルを取得"""
    bundle = db.query(models.Bundle).filter(models.Bundle.id == bundle_id).first()
    if not bundle:
        raise HTTPException(status_code=404, detail="バンドルが見つかりません")
    return bundle

@router.post("/", response_model=schemas.Bundle, status_code=status.HTTP_201_CREATED)
async def create_bundle(
    bundle: schemas.BundleCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """新しいバンドルを作成"""
    db_bundle = models.Bundle(**bundle.dict())
    db.add(db_bundle)
    db.commit()
    db.refresh(db_bundle)
    return db_bundle

@router.put("/{bundle_id}", response_model=schemas.Bundle)
async def update_bundle(
    bundle_id: int,
    bundle: schemas.BundleUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """バンドルを更新"""
    db_bundle = db.query(models.Bundle).filter(models.Bundle.id == bundle_id).first()
    if not db_bundle:
        raise HTTPException(status_code=404, detail="バンドルが見つかりません")
    
    update_data = bundle.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_bundle, key, value)
    
    db.add(db_bundle)
    db.commit()
    db.refresh(db_bundle)
    return db_bundle

@router.delete("/{bundle_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_bundle(
    bundle_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """バンドルを削除"""
    db_bundle = db.query(models.Bundle).filter(models.Bundle.id == bundle_id).first()
    if not db_bundle:
        raise HTTPException(status_code=404, detail="バンドルが見つかりません")
    
    db.delete(db_bundle)
    db.commit()
    return None
