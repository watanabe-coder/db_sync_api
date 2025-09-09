from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text, func
from sqlalchemy.orm import relationship
from .database import Base

class Bundle(Base):
    __tablename__ = "bundles"  # バンドルテーブル
    
    id = Column(Integer, primary_key=True, index=True)  # 主キー
    name = Column(String, nullable=False, index=True)  # バンドル名
    description = Column(Text, nullable=True)  # 説明
    is_used = Column(String(1), default='N', nullable=False)  # 使用中フラグ
    created_at = Column(DateTime(timezone=True), server_default=func.now())  # 作成日時
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())  # 更新日時
    
    # バンドルバインディングとのリレーションシップ
    bundle_bindings = relationship("BundleBinding", back_populates="bundle")

class Component(Base):
    __tablename__ = "components"  # コンポーネントテーブル
    
    id = Column(Integer, primary_key=True, index=True)  # 主キー
    name = Column(String, nullable=False, index=True)  # コンポーネント名
    description = Column(Text, nullable=True)  # 説明
    is_used = Column(String(1), default='N', nullable=False)  # 使用中フラグ
    created_at = Column(DateTime(timezone=True), server_default=func.now())  # 作成日時
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())  # 更新日時
    
    # バンドルバインディングとのリレーションシップ
    bundle_bindings = relationship("BundleBinding", back_populates="component")

class BundleBinding(Base):
    __tablename__ = "bundle_bindings"  # バンドルバインディングテーブル
    
    id = Column(Integer, primary_key=True, index=True)  # 主キー
    bundle_id = Column(Integer, ForeignKey("bundles.id"), nullable=False)  # バンドルID（外部キー）
    component_id = Column(Integer, ForeignKey("components.id"), nullable=False)  # コンポーネントID（外部キー）
    is_used = Column(String(1), default=None, nullable=True)  # 使用中フラグ
    linked_at = Column(DateTime(timezone=True), nullable=True)  # リンク日時
    created_at = Column(DateTime(timezone=True), server_default=func.now())  # 作成日時
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())  # 更新日時
    
    # リレーションシップ
    bundle = relationship("Bundle", back_populates="bundle_bindings")  # バンドルとの関連
    component = relationship("Component", back_populates="bundle_bindings")  # コンポーネントとの関連

class User(Base):
    __tablename__ = "users"  # ユーザーテーブル
    
    id = Column(Integer, primary_key=True, index=True)  # 主キー
    username = Column(String, unique=True, index=True, nullable=False)  # ユーザー名
    email = Column(String, unique=True, index=True, nullable=False)  # メールアドレス
    hashed_password = Column(String, nullable=False)  # ハッシュ化されたパスワード
    is_active = Column(Boolean, default=True)  # 有効フラグ
    is_superuser = Column(Boolean, default=False)  # スーパーユーザーフラグ
    created_at = Column(DateTime(timezone=True), server_default=func.now())  # 作成日時
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())  # 更新日時
