import uvicorn
if __name__ == '__main__':
    print('AquaSight 2.0 prototype | local browser: http://127.0.0.1:8000/citizen')
    uvicorn.run('backend.app:app',host='127.0.0.1',port=8000,reload=False)
