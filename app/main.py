from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordBearer
from typing import List, Optional
import uvicorn

from .database import SessionLocal, engine
from . import models, schemas, security

# データベーステーブルを作成
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="DB 同期 API",
    description="DBサーバーとクライアントデバイス間でデータを同期するためのAPI",
    version="1.0.0"
)

# CORSミドルウェアの設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 本番環境では特定のオリジンに制限してください
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# トークン認証のためのOAuth2スキーム
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

# データベース依存関係
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@app.get("/")
async def root():
    return {"message": "DB 同期 API が実行中です"}

# ルーターをインポートして登録
from .api import bundles, components, bundle_bindings, auth

app.include_router(auth.router, prefix="/api/v1", tags=["認証"])
app.include_router(bundles.router, prefix="/api/v1/bundles", tags=["バンドル"])
app.include_router(components.router, prefix="/api/v1/components", tags=["コンポーネント"])
app.include_router(bundle_bindings.router, prefix="/api/v1/bundle-bindings", tags=["バンドルバインディング"])

if __name__ == "__main__":
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
