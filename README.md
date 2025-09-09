# DB 同期 API

このAPIは、データベースサーバーとクライアントデバイスの間でデータを同期するためのミドルウェアとして機能し、BUNDLES、COMPONENTS、BUNDLE_BINDINGSテーブルのデータ同期を容易にします。

## 主な機能

- **認証**: クライアントアプリケーション向けOAuth2と自動同期向けJWT
- バンドル、コンポーネント、バインディングを管理する**エンドポイント**
- IS_USEDとLINKED_ATフィールドに基づくレコードの**同期**
- 適切なステータスコードとエラーハンドリングを備えた**RESTful**なAPI設計

## 前提条件

- Python 3.8以上
- PostgreSQL 12以上
- pip (Pythonパッケージマネージャー)

## インストール

1. リポジトリをクローン:
   ```bash
   git clone <repository-url>
   cd db_sync_api
   ```

2. 仮想環境を作成して有効化:
   ```bash
   python -m venv venv
   # Windowsの場合: venv\Scripts\activate
   # macOS/Linuxの場合: source venv/bin/activate
   ```

3. 依存パッケージをインストール:
   ```bash
   pip install -r requirements.txt
   ```

4. 環境設定:
   - `.env.example` を `.env` にコピー
   - `.env` ファイル内のデータベース接続情報などを更新

## データベース設定

1. PostgreSQLに新しいデータベースを作成:
   ```sql
   CREATE DATABASE db_sync;
   ```

2. データベースを初期化し、最初のスーパーユーザーを作成:
   ```bash
   python -m app.database_init
   ```

## アプリケーションの起動

開発サーバーを起動:
```bash
uvicorn app.main:app --reload
```

APIは `http://localhost:8000` で利用可能になります

## APIドキュメント

サーバー起動後、以下のURLでAPIドキュメントを確認できます:

- **インタラクティブAPIドキュメント**: `http://localhost:8000/docs`
- **代替APIドキュメント**: `http://localhost:8000/redoc`

## 認証

### OAuth2 (クライアントアプリケーション向け)

1. アクセストークンを取得:
   ```
   POST /api/v1/token
   Content-Type: application/x-www-form-urlencoded
   
   username=admin&password=admin
   ```

2. 取得したトークンをリクエストヘッダーに設定:
   ```
   Authorization: Bearer <アクセストークン>
   ```

### JWT (自動同期向け)

1. JWTトークンを取得 (管理者のみ):
   ```
   POST /api/v1/token/jwt?username=admin
   ```

2. 取得したトークンをリクエストヘッダーに設定:
   ```
   Authorization: Bearer <JWTトークン>
   ```

## APIエンドポイント

### バンドル

- `GET /api/v1/bundles/unused` - IS_USED='N'のバンドルを取得
- `GET /api/v1/bundles/used` - IS_USED='Y'のバンドルを取得
- `POST /api/v1/bundles/update-used` - クライアントからバンドルを更新

### コンポーネント

- `GET /api/v1/components/unused` - IS_USED='N'のコンポーネントを取得
- `GET /api/v1/components/used` - IS_USED='Y'のコンポーネントを取得
- `POST /api/v1/components/update-used` - クライアントからコンポーネントを更新

### バンドルバインディング

- `GET /api/v1/bundle-bindings/unlinked` - LINKED_ATがNULLのバインディングを取得
- `GET /api/v1/bundle-bindings/used` - IS_USEDがNULLでないバインディングを取得
- `POST /api/v1/bundle-bindings/update-used` - クライアントからバインディングを更新

## 開発

### テストの実行

```bash
pytest
```

### コードスタイル

このプロジェクトでは、コードフォーマットに `black` を、インポートのソートに `isort` を使用しています。

```bash
black .
isort .
```

## ライセンス

[MIT](LICENSE)
