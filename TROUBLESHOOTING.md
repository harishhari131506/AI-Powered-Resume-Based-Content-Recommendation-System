# Troubleshooting Guide

## Common Issues and Solutions

### Backend Issues

#### 1. "ModuleNotFoundError: No module named 'fastapi'"

**Problem**: Python dependencies not installed

**Solution**:
```bash
cd backend
python -m venv venv
venv\Scripts\activate  # Windows
# OR: source venv/bin/activate  # Mac/Linux
pip install -r requirements.txt
```

---

#### 2. "KeyError: 'API_KEY'" or "API_KEY not found"

**Problem**: Environment variables not configured

**Solution**:
1. Create `.env` file in `backend/` directory
2. Copy from `env.example`:
```env
API_KEY=your_actual_gemini_api_key
GOOGLE_API_KEY=your_actual_google_api_key
GOOGLE_CX_ID=your_actual_cx_id
```
3. Replace with real API keys

---

#### 3. "Address already in use" (Port 8000)

**Problem**: Another process using port 8000

**Solution**:
```bash
# Option 1: Kill existing process (Windows)
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# Option 1: Kill existing process (Mac/Linux)
lsof -ti:8000 | xargs kill -9

# Option 2: Use different port
uvicorn main:app --port 8001
```

---

#### 4. "Could not extract text from PDF"

**Problem**: PDF is image-based or corrupted

**Solutions**:
- Ensure PDF contains selectable text (not scanned image)
- Try a different PDF
- Check if PDF opens normally in PDF reader
- Reduce PDF size if very large (>10MB)

---

#### 5. "ChromaDB initialization failed"

**Problem**: ChromaDB connection issue

**Solution**:
- This is usually just a warning
- ChromaDB will use local mode (this is fine)
- If persisting, comment out ChromaDB code (optional feature)

---

#### 6. "Google API quota exceeded"

**Problem**: Hit free tier limits

**Solutions**:
- Wait 24 hours for quota reset
- Enable billing in Google Cloud Console
- Reduce number of searches per request
- Cache results to avoid repeated calls

---

#### 7. "Failed to parse skills JSON"

**Problem**: Gemini response not in expected format

**Solutions**:
- Check API_KEY is valid
- Try different prompt in gemini_client.py
- Add more error handling
- Check Gemini API status

---

### Frontend Issues

#### 8. "npm ERR! code ENOENT"

**Problem**: npm not installed or node_modules missing

**Solution**:
```bash
# Check Node.js installed
node --version

# Install dependencies
cd frontend
npm install
```

---

#### 9. "Module not found: Can't resolve 'axios'"

**Problem**: Dependencies not installed

**Solution**:
```bash
cd frontend
rm -rf node_modules
npm install
```

---

#### 10. "Network Error" or "ERR_CONNECTION_REFUSED"

**Problem**: Backend not running or wrong URL

**Solutions**:
1. Ensure backend is running:
```bash
cd backend
python main.py
```

2. Check backend URL in `frontend/src/api/client.js`:
```javascript
const API_BASE_URL = 'http://localhost:8000';
```

3. Check CORS settings in `backend/main.py`

---

#### 11. Tailwind styles not applying

**Problem**: Tailwind not configured properly

**Solution**:
```bash
cd frontend
npm install -D tailwindcss postcss autoprefixer
# Check tailwind.config.js exists
# Check postcss.config.js exists
# Restart dev server
npm start
```

---

#### 12. "React Hook useEffect has a missing dependency"

**Problem**: ESLint warning (not breaking)

**Solution**:
- This is just a warning, app still works
- Add suggested dependencies to useEffect
- Or disable specific ESLint rule

---

### API Issues

#### 13. "429 Too Many Requests"

**Problem**: API rate limit hit

**Solutions**:
- Wait before retrying
- Implement request throttling
- Upgrade API plan
- Cache responses

---

#### 14. "403 Forbidden" from Google APIs

**Problem**: API key restrictions

**Solutions**:
1. Check API key is valid
2. In Google Cloud Console:
   - Enable Custom Search API
   - Enable YouTube Data API v3
   - Remove IP restrictions (for testing)
   - Check referrer restrictions

---

#### 15. "Invalid Search Engine ID"

**Problem**: GOOGLE_CX_ID incorrect

**Solution**:
1. Go to https://programmablesearchengine.google.com/
2. Select your search engine
3. Copy the "Search engine ID"
4. Paste into `.env` as `GOOGLE_CX_ID`

---

### Upload Issues

#### 16. "Failed to upload resume"

**Problem**: File validation or processing error

**Solutions**:
- Ensure file is PDF format
- Check file size < 10MB
- Try different PDF
- Check backend logs for detailed error

---

#### 17. "No skills extracted from resume"

**Problem**: Resume text not parseable or no tech content

**Solutions**:
- Ensure resume contains technical skills
- Try resume with clear skill sections
- Check if PDF text is extractable (try copy-paste from PDF)
- Add more skills to resume content

---

### Runtime Issues

#### 18. "Recommendations taking too long"

**Problem**: API calls are slow

**Solutions**:
- Normal processing time: 10-20 seconds
- Check internet connection
- Reduce number of search queries
- Check Google API quotas not exceeded

---

#### 19. "No content found for your skills"

**Problem**: Search returned no results

**Solutions**:
- Check Google API credentials
- Try different/broader skills
- Check Custom Search Engine configuration
- Verify search engine has no site restrictions

---

#### 20. "Self-correction loop triggered but no improvement"

**Problem**: Even alternative queries return low-quality results

**Solutions**:
- Normal for very niche skills
- Adjust score thresholds in evaluator.py
- Expand search domains in Custom Search Engine
- Add more varied search query patterns

---

## Debugging Tips

### Enable Verbose Logging

**Backend**:
```python
# In main.py, change logging level
logging.basicConfig(level=logging.DEBUG)
```

**Frontend**:
```javascript
// Add console.log statements
console.log('API Response:', response);
```

---

### Check API Responses

**Browser DevTools**:
1. Open DevTools (F12)
2. Go to Network tab
3. Make request
4. Check response status and body

**Backend Logs**:
- Watch terminal running `python main.py`
- Look for error messages
- Check API response formats

---

### Test Individual Components

**Test Backend Endpoints**:
```bash
# Health check
curl http://localhost:8000/

# Test with Postman or Thunder Client
```

**Test Frontend Components**:
- Comment out API calls
- Use mock data
- Test UI elements independently

---

### Verify Environment

**Check Python Environment**:
```bash
which python  # Should point to venv
pip list      # See installed packages
```

**Check Node Environment**:
```bash
which node
node --version
npm list
```

---

## Performance Issues

### 21. "App is slow"

**Solutions**:
- Check network speed
- Reduce API calls
- Implement caching
- Use loading states
- Optimize images
- Check Chrome DevTools Performance tab

---

### 22. "High memory usage"

**Solutions**:
- Clear browser cache
- Restart backend server
- Check for memory leaks
- Limit ChromaDB collection size

---

## Still Having Issues?

1. **Check GitHub Issues**: Search for similar problems
2. **Check API Status**: 
   - Gemini: https://status.cloud.google.com/
   - Google APIs: https://status.cloud.google.com/
3. **Review Logs**: Check both backend and frontend console
4. **Simplify**: Test with minimal example
5. **Update Dependencies**: Ensure latest versions

---

## Useful Commands

### Backend
```bash
# Activate venv
cd backend
source venv/bin/activate  # Mac/Linux
venv\Scripts\activate     # Windows

# Install deps
pip install -r requirements.txt

# Run server
python main.py

# Check Python version
python --version

# See installed packages
pip list
```

### Frontend
```bash
# Install deps
cd frontend
npm install

# Run dev server
npm start

# Clear cache
rm -rf node_modules package-lock.json
npm install

# Check for updates
npm outdated
```

### Both
```bash
# Check ports
netstat -ano | findstr :8000  # Windows
lsof -ti:8000                  # Mac/Linux

# View logs
# Watch terminal outputs

# Test connectivity
curl http://localhost:8000/
curl http://localhost:3000/
```

---

## Emergency Fixes

### Nuclear Option - Fresh Start

**Backend**:
```bash
cd backend
rm -rf venv
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

**Frontend**:
```bash
cd frontend
rm -rf node_modules package-lock.json
npm install
```

---

## Getting Help

If still stuck:

1. **Check Documentation**:
   - README.md
   - API_DOCUMENTATION.md
   - PROJECT_STRUCTURE.md

2. **Review Code**:
   - Check function signatures
   - Verify API endpoints
   - Check data formats

3. **Test APIs Independently**:
   - Use Postman
   - Use curl
   - Use Thunder Client (VS Code)

4. **Simplify**:
   - Test with minimal data
   - Remove optional features
   - Use mock responses

---

**Remember**: Most issues are due to:
- Missing dependencies
- Incorrect API keys  
- Wrong URLs/ports
- Network issues

Check these first! 🔍

