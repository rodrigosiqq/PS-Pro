from app import create_app

app = create_app()

if __name__ == "__main__":
    # O debug=True é ótimo para desenvolvimento local
    app.run(debbug=True, port=5000)