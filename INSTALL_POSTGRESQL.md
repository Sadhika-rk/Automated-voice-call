# Installing PostgreSQL for Member 4

## 🎯 Why PostgreSQL?

Member 4 (Database & Dashboard) uses PostgreSQL for:
- **Call records storage** (admission & alumni)
- **Transcript management**
- **Dashboard statistics**
- **Admin authentication**
- **Analytics & reporting**

---

## 📥 Installation Options

### Option 1: Direct Download (Recommended - Easiest)

1. **Download PostgreSQL Installer**
   - Visit: https://www.enterprisedb.com/downloads/postgres-postgresql-downloads
   - Version: PostgreSQL 16.x for Windows x86-64
   - File: ~250 MB

2. **Run Installer**
   - Double-click the downloaded `.exe` file
   - Click "Next" through the wizard
   - **Important**: Remember the password you set for postgres user!
   - Default port: 5432 (keep this)
   - Install components: PostgreSQL Server, pgAdmin 4, Command Line Tools

3. **Installation takes 5-10 minutes**

---

### Option 2: Using Chocolatey (Requires Admin)

**Step 1: Open PowerShell as Administrator**
- Right-click PowerShell
- Select "Run as Administrator"

**Step 2: Install Chocolatey (if not installed)**
```powershell
Set-ExecutionPolicy Bypass -Scope Process -Force
[System.Net.ServicePointManager]::SecurityProtocol = [System.Net.ServicePointManager]::SecurityProtocol -bor 3072
iex ((New-Object System.Net.WebClient).DownloadString('https://community.chocolatey.org/install.ps1'))
```

**Step 3: Install PostgreSQL**
```powershell
choco install postgresql --yes
```

**Step 4: Set password**
```powershell
# After installation completes
cd "C:\Program Files\PostgreSQL\16\bin"
.\psql.exe -U postgres
# Enter password when prompted
# Then quit: \q
```

---

## ⚙️ Configure PostgreSQL for Member 4

### Step 1: Create Database

**Option A: Using pgAdmin (GUI)**
1. Open pgAdmin 4
2. Connect to PostgreSQL server
3. Right-click "Databases" → Create → Database
4. Name: `voice_automation_db`
5. Owner: postgres
6. Save

**Option B: Using Command Line**
```powershell
cd "C:\Program Files\PostgreSQL\16\bin"
.\psql.exe -U postgres

# In psql prompt:
CREATE DATABASE voice_automation_db;
CREATE USER voice_app WITH PASSWORD 'AppUser@2024!';
GRANT ALL PRIVILEGES ON DATABASE voice_automation_db TO voice_app;
\q
```

### Step 2: Update Member 4 Configuration

Edit: `d:\Automated_call\Automated-voice-call\member4\backend\.env`

**Change this line:**
```env
DATABASE_URL=sqlite+aiosqlite:///./member4_database.db
```

**To this:**
```env
DATABASE_URL=postgresql+asyncpg://voice_app:AppUser@2024!@localhost:5432/voice_automation_db
```

---

## 🚀 Start Member 4

After PostgreSQL is installed and configured:

```powershell
# Terminal 1: Start Member 4 Backend
cd d:\Automated_call\Automated-voice-call\member4\backend
python main.py
# Service will be on http://localhost:8003
```

---

## 🧪 Test Member 4

### Health Check
```powershell
Invoke-RestMethod -Uri "http://localhost:8003/health"
```

### Expected Response
```json
{
  "status": "ok",
  "module": "Member 4 — Database & Response Management",
  "timestamp": "2024-12-26T..."
}
```

### API Documentation
Open: http://localhost:8003/docs

---

## 📊 Database Schema

Member 4 creates these schemas automatically:
- **admin** - User authentication & system config
- **admission** - Enquiries, calls, transcripts
- **admission_call** - Call details & follow-ups
- **alumni** - Alumni profiles & calls
- **alumni_call** - Alumni call records

**Total Tables**: 15+ tables

---

## 🎨 React Dashboard (Optional)

After Member 4 backend is running:

```powershell
# Terminal 2: Start React Frontend
cd d:\Automated_call\Automated-voice-call\member4\frontend
npm install
npm start
# Dashboard opens at http://localhost:3000
```

---

## ⚠️ Troubleshooting

### Issue: "psql: error: connection to server failed"
**Solution**: PostgreSQL service not running
```powershell
# Check service status
Get-Service postgresql*

# Start service
Start-Service postgresql-x64-16
```

### Issue: "password authentication failed"
**Solution**: Reset postgres password
```powershell
# Edit pg_hba.conf to trust connections temporarily
# File location: C:\Program Files\PostgreSQL\16\data\pg_hba.conf
# Change "md5" to "trust" for local connections
# Restart PostgreSQL service
# Connect and reset password
```

### Issue: "port 5432 already in use"
**Solution**: Another service using port 5432
```powershell
netstat -ano | findstr :5432
# Kill the process or change PostgreSQL port
```

---

## 🔄 Alternative: Continue with SQLite

**Member 4 is already running with SQLite!**

If you want to demo quickly without PostgreSQL:
- ✅ Member 4 is currently running on port 8003
- ✅ Uses SQLite database (file-based)
- ✅ All APIs work
- ✅ Full functionality (except advanced PostgreSQL features)

**Limitation**: SQLite doesn't support some PostgreSQL-specific features:
- Advanced JSON queries
- Database views (dashboard stats will be basic)
- Concurrent writes (slower for high traffic)

**For demonstration and testing, SQLite works perfectly!**

---

## 📝 Quick Reference

| Item | Value |
|------|-------|
| **PostgreSQL Port** | 5432 |
| **Database Name** | voice_automation_db |
| **Username** | voice_app |
| **Password** | AppUser@2024! |
| **Member 4 Port** | 8003 |
| **Dashboard Port** | 3000 |

---

## 🎓 For Your Demo

**Option 1: With PostgreSQL (Production-like)**
- Shows full database capabilities
- Professional setup
- Best for final presentation

**Option 2: With SQLite (Quick Demo)**
- Already running!
- No installation needed
- Perfect for immediate testing
- Shows all functionality

**Both options work for your B.Tech demo! Choose based on time available.**

---

## ✅ Current Status

**Without PostgreSQL:**
- ✅ Member 4 backend running with SQLite
- ✅ Port 8003 active
- ✅ APIs functional
- ✅ Ready for testing

**After PostgreSQL install:**
- 🔄 Change DATABASE_URL in .env
- 🔄 Restart Member 4 backend
- ✅ Full production setup
- ✅ Advanced database features enabled

---

**Choose your path and Member 4 will work either way! 🚀**
