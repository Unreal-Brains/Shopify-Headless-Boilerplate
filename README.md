# Shopify Headless Boilerplate

A modern, full-stack headless Shopify boilerplate featuring a **FastAPI** backend and an **Astro** frontend. This setup allows for multi-tenant Shopify integration, automated product syncing, and a sleek, high-performance storefront.

---

## 🚀 Quick Start

### 1. Prerequisites
- **Node.js** (v18+)
- **Python** (3.9+)
- **PostgreSQL** (e.g., Neon.tech)
- **ngrok** (for local webhook testing and Shopify OAuth)

---

### ⚡ Easy Start (macOS)
The simplest way to get everything running is using the provided automation scripts:

```bash
# 1. Start the management menu
./dev.sh
```
- **Option 1**: Opens Backend, Frontend, and ngrok in **3 separate Terminal tabs** automatically.
- It will also handle initial setup (creating Python `venv`, running `npm install`, and copying `.env` from examples) if it's your first time.

---

### 2. Shopify App Setup
To connect this boilerplate to Shopify, you must create a custom application in the Shopify Partners Dashboard:

1.  **Create a Partner Account**: Go to [Shopify Partners](https://partners.shopify.com/) and create an account if you haven't.
2.  **Create an App**: 
    - Navigate to **Apps** > **Create app**.
    - Select **Create app manually**.
    - Give your app a name.
3.  **Configure App Settings**:
    - Go to **App Setup**.
    - **App URL**: Use your ngrok URL (e.g., `https://your-url.ngrok-free.dev`).
    - **Allowed redirection URL(s)**: `https://your-url.ngrok-free.dev/auth/callback`.
4.  **Get Credentials**:
    - Under **API Keys**, copy the **Client ID** (this is your `SHOPIFY_API_KEY`).
    - Copy the **Client Secret** (this is your `SHOPIFY_API_SECRET`).

---

### 3. Backend Configuration

1.  Navigate to the `backend` directory:
    ```bash
    cd backend
    ```
2.  Create a virtual environment and install dependencies:
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    pip install -r requirements.txt
    ```
3.  Configure Environment Variables:
    - Create a `.env` file in the `backend` folder (based on `.env.example`).
    - **IMPORTANT**: The `.env` file contains sensitive secrets and is excluded from Git via `.gitignore`. Never commit this file.
    
    ```env
    DATABASE_URL=your_postgresql_url
    SHOPIFY_API_KEY=your_client_id_from_earlier
    SHOPIFY_API_SECRET=your_client_secret_from_earlier
    APP_URL=https://your-ngrok-url.ngrok-free.dev
    ```

---

### 4. Frontend Configuration

1.  Navigate to the `frontend` directory:
    ```bash
    cd frontend
    ```
2.  Install dependencies:
    ```bash
    npm install
    ```
3.  Run the development server:
    ```bash
    npm run dev
    ```
    The frontend will be available at `http://localhost:4321`.

---

### 5. Running the Full Stack

#### Start the Backend:
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload --port 8000
```

#### Start the Frontend:
```bash
cd frontend
npm run dev
```

#### Expose your Backend (ngrok):
If you are testing OAuth or Webhooks, ensure your backend port (8000) is exposed:
```bash
ngrok http 8000
```
Update the `APP_URL` in your backend `.env` to match the ngrok URL.

---

## 🛠 Features
- **FastAPI Backend**: High-performance Python async API.
- **Astro Frontend**: Static-site generation with Svelte components for interactivity.
- **Multi-tenant Auth**: OAuth flow to install the app on multiple Shopify stores.
- **Product Sync**: Background tasks to fetch and cache Shopify products in PostgreSQL.
- **Storefront API**: Automatically generates Storefront Access Tokens for headless checkout.

## 🔒 Security
- **HMAC Verification**: All webhooks and OAuth callbacks are verified for authenticity.
- **Environment Isolation**: Secrets are managed via `.env` files (gitignored).
- **CORS Config**: Pre-configured to allow requests from specific origins.

## 📄 License
MIT, see [LICENSE](LICENSE). Free for personal and commercial use, including client stores.

Built by [Unreal Brains](https://unrealbrains.com). Product page: https://unrealbrains.com/boilerplates/shopify-headless
