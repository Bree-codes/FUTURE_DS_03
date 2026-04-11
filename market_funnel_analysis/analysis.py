import pandas as pd

def load_data():
    leads = pd.read_csv("data/olist_marketing_qualified_leads_dataset.csv")
    deals = pd.read_csv("data/olist_closed_deals_dataset.csv")

    # Merge datasets
    df = leads.merge(deals, on="mql_id", how="left")

    # Clean column names (good practice)
    df.columns = df.columns.str.strip()

    # Convert dates safely
    df['first_contact_date'] = pd.to_datetime(df['first_contact_date'], errors='coerce')
    df['won_date'] = pd.to_datetime(df['won_date'], errors='coerce')

    # Create conversion flag
    df['Converted'] = df['won_date'].notna().astype(int)

    return df


def kpis(df):
    total_leads = len(df)
    customers = df['Converted'].sum()

    conversion_rate = (
        (customers / total_leads) * 100
        if total_leads > 0 else 0
    )

    return total_leads, customers, conversion_rate


def channel_performance(df):
    channel_df = (
        df.groupby('origin')['Converted']
        .mean()
        .reset_index()
        .sort_values(by="Converted", ascending=False)
    )

    # Convert to percentage (optional but better for visuals)
    channel_df['Converted'] = channel_df['Converted'] * 100

    return channel_df