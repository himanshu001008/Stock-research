import pandas as pd
from stock_analyzer_class import StockAnalyzer


def main():
    # Available stock files
    stock_files = {
        "JIOFIN": "CSV/JIOFIN.csv",
        "RELIANCE": "CSV/RELIANCE.csv",
        "TATAPOWER": "CSV/TATAPOWER.csv",
        "ADANIGREEN": "CSV/ADANIGREEN.csv"
    }

    # -------- USER INPUT --------
    stock_name = input(
        "Enter stock name (JIOFIN / RELIANCE / TATAPOWER / ADANIGREEN): "
    ).upper()

    if stock_name not in stock_files:
        print("Invalid stock name")
        return

    try:
        top_n = int(input("Enter number of anomaly entries to show (5 or 10): "))
    except ValueError:
        print("Invalid number")
        return

    print(f"\n===== Analyzing {stock_name} =====")

    # -------- LOAD CSV --------
    df = pd.read_csv(stock_files[stock_name])

    # Clean column names
    df.columns = df.columns.str.strip()

    # -------- AUTO-DETECT DATE COLUMN --------
    date_col = None
    for col in df.columns:
        if "date" in col.lower():
            date_col = col
            break

    if date_col is None:
        date_col = df.columns[0]

    # Convert date column
    df[date_col] = pd.to_datetime(df[date_col], errors="coerce")
    df = df.dropna(subset=[date_col])
    df = df.sort_values(by=date_col)

    # Standardize date column name
    df.rename(columns={date_col: "Date"}, inplace=True)

    # -------- ANALYSIS --------
    analyzer = StockAnalyzer(df)
    analyzer.clean_data()
    analyzer.calculate_indicators()
    anomalies = analyzer.detect_anomalies()

    # -------- SAVE ANOMALIES CSV --------
    anomalies_df = pd.DataFrame(
        anomalies, columns=["Date", "Anomaly_Type", "Value"]
    )
    anomalies_df.to_csv("anomalies.csv", index=False)

    # -------- DISPLAY TOP N --------
    print(f"\nDetected {len(anomalies)} anomalies.")
    print(f"Showing top {top_n} anomalies:\n")

    for i, row in anomalies_df.head(top_n).iterrows():
        if pd.notna(row["Value"]):
            print(
                f"{i+1}. {row['Date'].date()} – "
                f"{row['Anomaly_Type']} ({row['Value']})"
            )
        else:
            print(
                f"{i+1}. {row['Date'].date()} – "
                f"{row['Anomaly_Type']}"
            )

    # -------- REPORT & VISUALIZATION --------
    analyzer.generate_report()
    analyzer.visualize_anomalies()

    print("\nFiles generated successfully:")
    print("- anomalies.csv")
    print("- anomaly_report.txt")
    print("- anomaly_plot.png")
    print("- system_log.txt")


if __name__ == "__main__":
    main()
    