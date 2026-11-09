import uvicorn
from pathlib import Path
from dotenv import load_dotenv
if __name__ == '__main__':
    # Local convenience only. Vercel imports app.py and uses its own secret store.
    # Explicit shell environment variables always take precedence over this file.
    load_dotenv(Path(__file__).resolve().parent / '.env', override=False)
    print('AquaSight 2.0 prototype | local browser: http://127.0.0.1:8000/citizen')
    uvicorn.run('backend.app:app',host='127.0.0.1',port=8000,reload=False)
