# ⚠️ Known Issues & Fixes

## Issue: NumPy 2.0 Compatibility Error

### Error Message
```
AttributeError: `np.float_` was removed in the NumPy 2.0 release. Use `np.float64` instead.
```

### Cause
ChromaDB 0.4.18 is not compatible with NumPy 2.0.

### ✅ Solution (ALREADY FIXED)
The `requirements.txt` has been updated to include `numpy<2.0.0` which will install NumPy 1.26.x instead.

### If You Still See This Error

**Option 1: Reinstall Dependencies (Recommended)**
```bash
cd backend
pip uninstall numpy chromadb -y
pip install -r requirements.txt
```

**Option 2: Manual NumPy Downgrade**
```bash
pip install "numpy<2.0.0" --force-reinstall
```

**Option 3: Upgrade ChromaDB (Alternative)**
```bash
pip install chromadb>=0.4.22
```

### Verification
After fixing, you should see NumPy 1.26.x installed:
```bash
pip show numpy
```

Should show: `Version: 1.26.4` or similar (any 1.x version)

---

## Other Common Issues

### Missing API Keys
**Error**: `API_KEY not found in environment variables`

**Solution**: Create `.env` file in `backend/` directory and add:
```env
API_KEY=your_gemini_api_key_here
GOOGLE_API_KEY=your_google_api_key_here
GOOGLE_CX_ID=your_custom_search_engine_id_here
```

### Port Already in Use
**Error**: `Address already in use`

**Solution**:
```bash
# Use different port
uvicorn main:app --port 8001
```

### Module Not Found
**Error**: `ModuleNotFoundError: No module named 'fastapi'`

**Solution**:
```bash
cd backend
pip install -r requirements.txt
```

---

For more issues, see [TROUBLESHOOTING.md](TROUBLESHOOTING.md)

