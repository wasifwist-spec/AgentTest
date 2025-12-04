# PostgreSQL Installation for Windows

## Option 1: Direct Download (Recommended - No Docker)

### Step 1: Download PostgreSQL

1. Go to: https://www.postgresql.org/download/windows/
2. Click "Download the installer"
3. Download **PostgreSQL 16** (latest version)
4. Run the installer

### Step 2: Installation Settings

During installation, use these settings:

- **Installation Directory**: Default is fine (C:\Program Files\PostgreSQL\16)
- **Components**: Select all (PostgreSQL Server, pgAdmin 4, Command Line Tools)
- **Data Directory**: Default is fine
- **Password**: Set password to: `dev_password` (or remember what you choose)
- **Port**: `5432` (default)
- **Locale**: Default

**IMPORTANT**: Remember the password you set!

### Step 3: Create Database

After installation:

1. Open **pgAdmin 4** (should be installed with PostgreSQL)
2. Connect to PostgreSQL (it will ask for the password you set)
3. Right-click on "Databases" → "Create" → "Database"
4. Database name: `eduai_dev`
5. Owner: `postgres`
6. Click "Save"

### Step 4: Create User

In pgAdmin:

1. Expand "PostgreSQL 16" → Right-click "Login/Group Roles"
2. Create → Login/Group Role
3. General tab:
   - Name: `eduai`
4. Definition tab:
   - Password: `dev_password`
5. Privileges tab:
   - Can login?: Yes
   - Superuser?: Yes (for development)
6. Click "Save"

### Step 5: Grant Permissions

1. Right-click on the `eduai_dev` database
2. Properties → Security tab
3. Add privilege for user `eduai`
4. Grant ALL privileges
5. Click "Save"

### Step 6: Update Backend .env (if needed)

If you used different credentials, update `backend/.env`:

```bash
DATABASE_URL=postgresql+asyncpg://your_user:your_password@localhost:5432/eduai_dev
```

---

## Option 2: Simpler Alternative - Use SQLite (No Installation)

If PostgreSQL is too complex, we can use SQLite for testing (no installation needed):

I can modify the backend to use SQLite instead. Just let me know!

---

## Verify Installation

Open Command Prompt and run:

```bash
psql -U eduai -d eduai_dev
```

Enter password: `dev_password`

If you see `eduai_dev=#`, PostgreSQL is working!

Type `\q` to exit.

---

## Quick Status Check

After installation, run this to verify PostgreSQL is running:

```bash
# Check if PostgreSQL service is running
sc query postgresql-x64-16
```

Should show "STATE: RUNNING"

---

**Need Help?** Let me know if you get stuck at any step!
