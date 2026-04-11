import pandas as pd

def load_data(path):
    df = pd.read_csv(path)
    df.dropna(inplace=True)
    return df


def add_features(df):
    df['Visitor_to_Lead'] = df['Leads'] / df['Visitors']
    df['Lead_to_Customer'] = df['Customers'] / df['Leads']
    df['Visitor_to_Customer'] = df['Customers'] / df['Visitors']

    df['Drop_V_to_L'] = 1 - df['Visitor_to_Lead']
    df['Drop_L_to_C'] = 1 - df['Lead_to_Customer']

    return df


def kpis(df):
    return (
        df['Visitors'].sum(),
        df['Leads'].sum(),
        df['Customers'].sum(),
        (df['Customers'].sum() / df['Visitors'].sum()) * 100
    )


def channel_performance(df):
    return df.groupby('Channel')[
        ['Visitor_to_Lead', 'Lead_to_Customer']
    ].mean().reset_index()