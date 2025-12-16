import pandas as pd
from anomaly_utils import notify, log_message


class StockAnalyzer:
    def __init__(self, df):
        self.df = df 
        self.anomalies = []

    def clean_data(self):
    
        log_message("Cleaning data")
    # Standardize column names
        self.df.columns = self.df.columns.str.strip().str.title()
    # Force Date to datetime
        self.df["Date"] = pd.to_datetime(self.df["Date"], errors="coerce")
    # Force numeric columns
        numeric_cols = ["Open", "High", "Low","Close","Volume"]
        for col in numeric_cols:
                 if col in self.df.columns:
                    self.df[col] = (
                        self.df[col]
                        .astype(str)
                        .str.replace(",", "", regex=False)
                ).astype(float)
    # Drop invalid rows
        self.df.dropna(subset=["Date", "Close"], inplace=True)
        log_message(f"Rows after cleaning: {len(self.df)}")

    def calculate_indicators(self):
        log_message("Calculating indicators")

        # Daily return
        self.df["Return"] = self.df["Close"].pct_change()
  
        # Rolling volatility
        self.df["Volatility"] = self.df["Return"].rolling(10).std()
        self.df["Avg_Volatility"] = self.df["Volatility"].rolling(10).mean()

        # Volume rolling average
        self.df["Avg_Volume"] = self.df["Volume"].rolling(10).mean()

        # Z-score for Close price
        self.df["Z_Score"] = (
            (self.df["Close"] - self.df["Close"].mean())
            / self.df["Close"].std()
        )

    @notify
    def detect_anomalies(self):
        """
        Detect anomalies based on defined rules
        """
        log_message("Detecting anomalies")

        for _, row in self.df.iterrows():
            if pd.isna(row["Return"]):
                continue

            # Price spike
            if row["Return"] > 0.05:
                self.anomalies.append(
                    (row["Date"], "Price Spike", round(row["Return"] * 100, 2))
                )

            # Price drop
            elif row["Return"] < -0.05:
                self.anomalies.append(
                    (row["Date"], "Price Drop", round(row["Return"] * 100, 2))
                )

            # Volatility anomaly
            if (
                not pd.isna(row["Volatility"])
                and not pd.isna(row["Avg_Volatility"])
                and row["Volatility"] > 2 * row["Avg_Volatility"]
            ):
                self.anomalies.append(
                    (row["Date"], "Volatility Breakout", None)
                )

            # Volume surge
            if (
                not pd.isna(row["Avg_Volume"])
                and row["Volume"] > 2 * row["Avg_Volume"]
            ):
                self.anomalies.append(
                    (row["Date"], "Volume Surge", None)
                )

            # Z-score outlier
            if abs(row["Z_Score"]) > 3:
                self.anomalies.append(
                    (row["Date"], "Z-Score Outlier", round(row["Z_Score"], 2))
                )

        log_message(f"Total anomalies detected: {len(self.anomalies)}")
        return self.anomalies

    def generate_report(self, filename="anomaly_report.txt"):
        """
        Generate text report of anomalies
        """
        log_message("Generating anomaly report")

        with open(filename, "w") as file:
            file.write("Stock Price Anomaly Report\n")
            file.write("=" * 35 + "\n\n")
            file.write(f"Total anomalies detected: {len(self.anomalies)}\n\n")

            for i, anomaly in enumerate(self.anomalies, start=1):
                date, anomaly_type, value = anomaly
                if value is not None:
                    file.write(
                        f"{i}. {date.date()} - {anomaly_type} ({value})\n"
                    )
                else:
                    file.write(
                        f"{i}. {date.date()} - {anomaly_type}\n"
                    )

    def visualize_anomalies(self):
        log_message("Generating anomaly plot")

        import matplotlib.pyplot as plt

    # HARD CHECK
        if self.df.empty:
            print("❌ DataFrame is empty. Plot cannot be generated.")
            log_message("Plot skipped: empty DataFrame")
            return

        print("✔ Plotting data points:", len(self.df))
        print("✔ Close dtype:", self.df["Close"].dtype)
        print("✔ Date dtype:", self.df["Date"].dtype)

        plt.figure(figsize=(12, 6))

    # Plot close price
        plt.plot(
            self.df["Date"],
            self.df["Close"],
            color="blue",
            label="Close Price"
        )

    # Plot anomaly points
        if self.anomalies:
            anomaly_dates = set(a[0] for a in self.anomalies)
            anomaly_df = self.df[self.df["Date"].isin(anomaly_dates)]

            plt.scatter(
                anomaly_df["Date"],
                anomaly_df["Close"],
                color="red",
                s=50,
                label="Anomalies"
            )

        plt.title("Stock Price Anomalies")
        plt.xlabel("Date")
        plt.ylabel("Close Price")
        plt.legend()
        plt.grid(True)

        plt.savefig("anomaly_plot.png")
        plt.close()

        log_message("Anomaly plot saved successfully")


