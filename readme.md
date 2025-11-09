echo "# Delivery Project

FastAPI orqali delivery app

## O'rnatish

\`\`\`bash
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
\`\`\`

## Ishga tushirish

\`\`\`bash
uvicorn main:app --reload
\`\`\`" > README.md
```

---

## 🔐 **4-QADAM: .env fayl (agar ishlatilsa)**

Agar database parol yoki secret key'lar ishlatilsa, ularni `.env` ga qo'ying:

**.env fayl yarating:**
```
DATABASE_URL=postgresql://username:password@localhost/delivery_db
SECRET_KEY=your-secret-key-here