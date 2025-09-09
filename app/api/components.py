from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from .. import models, schemas, security
from ..database import get_db

router = APIRouter()

@router.get("/unused", response_model=List[schemas.Component])
async def get_unused_components(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """IS_USED='N'のコンポーネントを全て取得"""
    components = db.query(models.Component).filter(models.Component.is_used == 'N').all()
    return components

@router.get("/used", response_model=List[schemas.Component])
async def get_used_components(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """IS_USED='Y'のコンポーネントを全て取得"""
    components = db.query(models.Component).filter(models.Component.is_used == 'Y').all()
    return components

@router.post("/update-used", response_model=schemas.ResponseMessage)
async def update_used_components(
    components: List[schemas.ComponentUpdate],
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """クライアントからIS_USED='Y'のコンポーネントを更新"""
    updated_count = 0
    for component_data in components:
        db_component = db.query(models.Component).filter(models.Component.id == component_data.id).first()
        if db_component:
            db_component.is_used = 'Y'
            updated_count += 1
    
    db.commit()
    return {"detail": f"{updated_count}件のコンポーネントを更新しました"}

@router.get("/{component_id}", response_model=schemas.Component)
async def get_component(
    component_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """IDで特定のコンポーネントを取得"""
    component = db.query(models.Component).filter(models.Component.id == component_id).first()
    if not component:
        raise HTTPException(status_code=404, detail="コンポーネントが見つかりません")
    return component

@router.post("/", response_model=schemas.Component, status_code=status.HTTP_201_CREATED)
async def create_component(
    component: schemas.ComponentCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """新しいコンポーネントを作成"""
    db_component = models.Component(**component.dict())
    db.add(db_component)
    db.commit()
    db.refresh(db_component)
    return db_component

@router.put("/{component_id}", response_model=schemas.Component)
async def update_component(
    component_id: int,
    component: schemas.ComponentUpdate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """コンポーネントを更新"""
    db_component = db.query(models.Component).filter(models.Component.id == component_id).first()
    if not db_component:
        raise HTTPException(status_code=404, detail="コンポーネントが見つかりません")
    
    update_data = component.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(db_component, key, value)
    
    db.add(db_component)
    db.commit()
    db.refresh(db_component)
    return db_component

@router.delete("/{component_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_component(
    component_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(security.get_current_active_user)
):
    """コンポーネントを削除"""
    db_component = db.query(models.Component).filter(models.Component.id == component_id).first()
    if not db_component:
        raise HTTPException(status_code=404, detail="コンポーネントが見つかりません")
    
    db.delete(db_component)
    db.commit()
    return None
