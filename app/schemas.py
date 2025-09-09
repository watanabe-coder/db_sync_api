from pydantic import BaseModel, EmailStr, Field
from typing import Optional, List
from datetime import datetime

# 共通プロパティ
class BaseSchema(BaseModel):
    class Config:
        from_attributes = True

# ユーザー関連のスキーマ
class UserBase(BaseSchema):
    """ユーザー基本スキーマ"""
    username: str
    email: EmailStr
    is_active: Optional[bool] = True
    is_superuser: bool = False

class UserCreate(UserBase):
    """ユーザー作成用スキーマ（パスワードを含む）"""
    password: str

class UserUpdate(UserBase):
    """ユーザー更新用スキーマ（オプショナルフィールド）"""
    password: Optional[str] = None

class UserInDBBase(UserBase):
    """データベース用ユーザースキーマの基本クラス"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

class User(UserInDBBase):
    """レスポンス用ユーザースキーマ"""
    pass

class UserInDB(UserInDBBase):
    """データベース用ユーザースキーマ（ハッシュ化パスワードを含む）"""
    hashed_password: str

# トークン関連のスキーマ
class Token(BaseModel):
    """アクセストークンとその種類を格納するスキーマ"""
    access_token: str
    token_type: str

class TokenData(BaseModel):
    """トークンに含まれるデータのスキーマ"""
    username: str | None = None

# バンドル関連のスキーマ
class BundleBase(BaseModel):
    """バンドル基本スキーマ"""
    name: str
    description: Optional[str] = None
    is_used: str = 'N'

class BundleCreate(BundleBase):
    """バンドル作成用スキーマ"""
    pass

class BundleUpdate(BundleBase):
    """バンドル更新用スキーマ（全てのフィールドがオプショナル）"""
    name: Optional[str] = None
    is_used: Optional[str] = None

class Bundle(BundleBase):
    """レスポンス用バンドルスキーマ"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# コンポーネント関連のスキーマ
class ComponentBase(BaseModel):
    """コンポーネント基本スキーマ"""
    name: str
    description: Optional[str] = None
    is_used: str = 'N'

class ComponentCreate(ComponentBase):
    """コンポーネント作成用スキーマ"""
    pass

class ComponentUpdate(ComponentBase):
    """コンポーネント更新用スキーマ（全てのフィールドがオプショナル）"""
    name: Optional[str] = None
    is_used: Optional[str] = None

class Component(ComponentBase):
    """レスポンス用コンポーネントスキーマ"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# バンドルバインディング関連のスキーマ
class BundleBindingBase(BaseModel):
    """バンドルバインディング基本スキーマ"""
    bundle_id: int
    component_id: int
    is_used: Optional[str] = None
    linked_at: Optional[datetime] = None

class BundleBindingCreate(BundleBindingBase):
    """バンドルバインディング作成用スキーマ"""
    pass

class BundleBindingUpdate(BundleBindingBase):
    """バンドルバインディング更新用スキーマ（全てのフィールドがオプショナル）"""
    bundle_id: Optional[int] = None
    component_id: Optional[int] = None
    is_used: Optional[str] = None
    linked_at: Optional[datetime] = None

class BundleBinding(BundleBindingBase):
    """レスポンス用バンドルバインディングスキーマ"""
    id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True

# レスポンスメッセージ用スキーマ
class ResponseMessage(BaseModel):
    """シンプルなメッセージレスポンス用スキーマ"""
    detail: str
