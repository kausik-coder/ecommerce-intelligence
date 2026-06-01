import pandas as pd
from prophet import Prophet
import matplotlib.pyplot as plt
from db_connect import get_engine

engine = get_engine()

query = """
SELECT
    order_date AS ds,
    SUM(amount) AS y
FROM orders
WHERE status = 'Completed'
GROUP BY order_date
ORDER BY order_date
"""

df = pd.read_sql(query, engine)
df["ds"] = pd.to_datetime(df["ds"])

model = Prophet(yearly_seasonality=True,
                weekly_seasonality=True,
                daily_seasonality=False)
model.fit(df)

future = model.make_future_dataframe(periods=30)
forecast = model.predict(future)

forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].to_csv(
    "data/sales_forecast.csv", index=False)
print("Sales forecast saved to data/sales_forecast.csv")

fig = model.plot(forecast)
plt.title("Sales Forecast - Next 30 Days")
plt.savefig("data/forecast_plot.png")
plt.show()