# KPI Dashboard - Streamlit Application

A comprehensive, interactive KPI dashboard built with Streamlit for analyzing transactional and operational data. This dashboard provides real-time insights, visualizations, and automated analysis of business metrics.

## 🚀 Features

### Key Performance Indicators (KPIs)
- **Total Revenue**: Sum of all transaction amounts
- **Average Order Value (AOV)**: Revenue per order
- **Unique Clients**: Number of distinct users
- **Total Cashback Generated**: Sum of cashback amounts (if available)
- **Conversion Rate**: Percentage of users who placed orders
- **Retention Rate**: Percentage of users with multiple transactions
- **Churn Rate**: Percentage of users who stopped transacting

### Visualizations

#### Core Analytics
1. **Revenue Over Time**
   - Daily revenue line chart
   - Optional 7-day rolling average overlay

2. **Active Transactions per Week**
   - Weekly transaction count bar chart
   - 4-week rolling average trend line

3. **ARPU (Average Revenue Per User) Over Time**
   - Monthly ARPU bar chart
   - Tracks revenue efficiency per user

4. **Correlation: Active Users vs Total Revenue**
   - Scatter plot with trend line
   - R² correlation coefficient
   - Detailed textual analysis

5. **Distribution of Order Values**
   - Histogram showing order value distribution

#### Advanced Analytics
6. **Revenue Treemap**
   - Visual breakdown by category or partner
   - Shows percentage contribution
   - Interactive hover details

7. **Pareto Analysis (80/20)**
   - Revenue concentration analysis
   - By Category or By Partner
   - Cumulative percentage line
   - 80% threshold indicator

#### Operations Analytics
8. **Payment Method Breakdown**
   - Pie chart showing payment method distribution
   - Revenue and transaction count breakdown
   - Percentage analysis

### Data Filtering
- **Date Range Filter**: Select custom date ranges
- **Sector Filter**: Filter by business sector (if available)
- **Partner/Category Filter**: Filter by partner name or product category
- **Select All / Deselect All**: Quick selection controls

### Automated Insights
- Period-over-period comparison
- Revenue trend analysis
- User growth insights
- AOV performance tracking
- Cashback performance (if available)
- Summary recommendations

## 📋 Requirements

### Python Packages
```
streamlit
pandas
numpy
plotly
scipy
```

### Installation
```bash
pip install streamlit pandas numpy plotly scipy
```

## 🏃 Getting Started

### 1. Navigate to the App Directory
```bash
cd App
```

### 2. Run the Application
```bash
streamlit run main.py
```

The application will automatically open in your default web browser at `http://localhost:8501`

### Alternative: Run from Parent Directory
```bash
streamlit run App/main.py
```

## 📊 Data Requirements

### Required Columns
Your CSV file must contain the following columns (you can map custom column names via the UI):

- **Date/Time Column**: Transaction timestamp
  - Examples: `date`, `order_date`, `created_at`, `timestamp`, `datetime`
  
- **User ID Column**: Unique user identifier
  - Examples: `user_id`, `customer_id`, `client_id`, `account_id`
  
- **Order ID Column**: Unique transaction identifier
  - Examples: `order_id`, `transaction_id`, `orderid`, `txn_id`
  
- **Amount Column**: Transaction amount
  - Examples: `amount`, `total`, `revenue`, `order_value`, `price`

### Optional Columns (for enhanced features)
- **Payment Method**: `payment_method`, `payment_type`, `payment`, `payment_mode`
- **Product Category**: `product_category`
- **Partner Name**: `partner_name`, `partners`
- **Sector**: `sector`
- **Cashback**: `cashback`, `cash_back`, `cb`, `cb_amount`

## 📖 Usage Guide

### Step 1: Upload Your Data
1. Click "Upload CSV" in the sidebar
2. Select your CSV file containing transactional data

### Step 2: Map Your Columns
The app will attempt to auto-detect column names, but you can manually map:
- Date column
- User ID column
- Order ID column
- Amount column

### Step 3: Launch Analysis
Click the **"🚀 Launch Analysis"** button to process your data

### Step 4: Filter Your Data (Optional)
- Adjust the date range in the sidebar
- Apply sector filters (if available)
- Filter by partner or category
- Use "Select All" / "Deselect All" for quick selection

### Step 5: Explore Visualizations
- View KPIs at the top
- Scroll through interactive charts
- Switch between Chart and Data tabs for each visualization
- Review automated insights at the bottom

## 🎨 Theme & Customization

The dashboard features a dark theme with Joko green (#32CD32) accent colors:
- Dark background (#111111)
- Secondary dark background (#232323)
- White text
- Green accent for metrics and interactive elements

Theme configuration is stored in `.streamlit/config.toml`

## 📁 Project Structure

```
App/
├── main.py                    # Main Streamlit application
├── Logo.png                   # Application logo
├── joko_transactions_dataset.csv  # Sample dataset
├── .streamlit/
│   └── config.toml           # Streamlit configuration
└── README.md                  # This file
```

## 🔧 Technical Details

### Data Processing
- Automatic date parsing with multiple format support
- Numeric normalization (handles currency symbols, commas)
- Missing value handling
- Data type coercion

### Performance
- Cached data loading for faster processing
- Efficient pandas operations
- Interactive Plotly charts with hover details

### Data Privacy
- All calculations performed in-memory
- No data is stored or transmitted
- Local processing only

## 🐛 Troubleshooting

### Common Issues

**Issue**: "No valid rows after cleaning"
- **Solution**: Check your column mapping and ensure required columns contain valid data

**Issue**: Charts not displaying
- **Solution**: Verify your date range includes data, and check that filters haven't excluded all rows

**Issue**: Payment method chart not showing
- **Solution**: Ensure your CSV contains a payment method column with one of the recognized names

**Issue**: Import errors
- **Solution**: Install all required packages: `pip install streamlit pandas numpy plotly scipy`

## 📝 Notes

- The dashboard automatically handles various date formats
- Currency symbols and thousand separators are automatically cleaned
- Empty or invalid rows are filtered out during processing
- All visualizations are interactive and exportable

## 📄 License

This project is for internal use by Joko.

## 👤 Support

For issues or questions, please contact the development team.

---

**Version**: 1.0  
**Last Updated**: 2024

