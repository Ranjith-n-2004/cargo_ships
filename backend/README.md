# Green Fleet Django Backend

## Run

```powershell
cd D:\Cargo_ships\backend
..\myenv\Scripts\python.exe manage.py migrate
..\myenv\Scripts\python.exe manage.py runserver 127.0.0.1:8000
```

Copy `.env.example` to `.env` and set a secret. The default configuration uses SQLite only for local development. Set `DB_ENGINE=mysql` and provide MySQL variables for MySQL.

New operators can register through the frontend Sign In page. The API creates a non-staff, non-superuser account and returns a JWT after validation. No account is seeded.

Create an administrator explicitly only when administrative access is needed:

```powershell
..\myenv\Scripts\python.exe manage.py createsuperuser
```

## API

- Health: `GET /api/health/`
- Auth: `/api/auth/register/`, `/api/auth/login/`, `/api/auth/logout/`, `/api/auth/profile/`, `/api/auth/password/change/`
- Vessel/cargo/voyage CRUD: `/api/vessels/`, `/api/cargo/`, `/api/voyages/`
- Dashboard: `/api/dashboard/summary/`
- Route, prediction, accounting, weather, AIS, optimization, benchmark and report contracts are available at `/api/...`
- OpenAPI: `/api/schema/`
- Swagger: `/api/docs/`

The frontend base URL should be `http://127.0.0.1:8000/api`.
