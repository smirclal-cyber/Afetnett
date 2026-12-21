import os

# Testler sabit bir imza anahtarıyla çalışır; uygulama anahtarı buradan okur.
os.environ.setdefault("JWT_SECRET", "test-secret-key-0123456789-abcdefghijklmnopqrstuvwxyz")
