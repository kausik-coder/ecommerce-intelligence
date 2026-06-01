import pandas as pd
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import classification_report
import pickle
from db_connect import get_engine

engine = get_engine()

query = """
SELECT
    c.customer_id,
    c.region,
    COUNT(o.order_id) AS total_orders,
    SUM(o.amount) AS total_spent,
    AVG(o.amount) AS avg_order_value,
    MAX(o.order_date) AS last_order_date,
    DATEDIFF(CURDATE(), MAX(o.order_date)) AS days_since_last_order,
    SUM(CASE WHEN o.status = 'Returned' THEN 1 ELSE 0 END) AS total_returns
FROM customers c
LEFT JOIN orders o ON c.customer_id = o.customer_id
GROUP BY c.customer_id, c.region
"""

df = pd.read_sql(query, engine)
df["churned"] = (df["days_since_last_order"] > 90).astype(int)
df["region_encoded"] = pd.factorize(df["region"])[0]
features = ["total_orders", "total_spent", "avg_order_value",
            "days_since_last_order", "total_returns", "region_encoded"]

X = df[features].fillna(0)
y = df["churned"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42)
model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

print("Churn Model Performance:")
print(classification_report(y_test, model.predict(X_test)))

with open("churn_model.pkl", "wb") as f:
    pickle.dump(model, f)

df["churn_probability"] = model.predict_proba(X)[:, 1]
df["churn_risk"] = pd.cut(df["churn_probability"],
                          bins=[0, 0.3, 0.6, 1.0],
                          labels=["Low", "Medium", "High"])

df.to_csv("data/churn_predictions.csv", index=False)
print("Churn predictions saved to data/churn_predictions.csv")