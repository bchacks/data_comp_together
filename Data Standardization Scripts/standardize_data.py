import pandas as pd
import glob
import os
import re

def clean_business_unit(bu):
    if pd.isna(bu): return "Other/Corporate"
    bu = str(bu).strip().lower()
    if 'pratt' in bu: return "Pratt & Whitney"
    if 'collins' in bu or 'colins' in bu: return "Collins Aerospace"
    if 'raytheon' in bu or 'rmd' in bu or 'ris' in bu: return "Raytheon"
    if 'corporate' in bu or 'enterprise' in bu: return "Other/Corporate"
    return "Other/Corporate"

def clean_business_function(func):
    if pd.isna(func): return "Other"
    func = str(func).strip().lower()
    if any(x in func for x in ['eng', 'software', 'developer', 'systems', 'cyber', 'mech', 'seit']):
        return "Engineering"
    if any(x in func for x in ['supply', 'procurement', 'gscm', 'logistics', 'production control', 'ops', 'operations', 'manufacturing']):
        return "Operations/Supply Chain"
    if 'finance' in func or 'financr' in func: return "Finance"
    if 'pmo' in func or 'program' in func or 'project' in func: return "Program Management"
    if 'dt' in func or 'it' in func or 'digital' in func: return "Digital Technology"
    if 'hr' in func or 'human' in func: return "Human Resources"
    if 'contract' in func: return "Contracts"
    if 'quality' in func or 'q&pe' in func or 'inspection' in func: return "Quality"
    if 'ehs' in func: return "EHS"
    if 'legal' in func: return "Legal"
    return "Other"

def clean_pay_grade(grade):
    if pd.isna(grade): return "Unknown"
    grade = str(grade).strip().upper()
    match = re.search(r'([PMTRS]\d)', grade)
    if match: return match.group(1)
    if 'INTERN' in grade: return "Intern"
    if 'HOURLY' in grade: return "Hourly"
    if 'LDP' in grade: return "LDP"
    return "Other"

def clean_currency(val):
    if pd.isna(val): return 0.0
    val = str(val).replace('$', '').replace(',', '').strip()
    try:
        return float(val)
    except ValueError:
        return 0.0

def clean_percentage(val):
    if pd.isna(val): return 0.0
    val = str(val).replace('%', '').strip()
    try:
        return float(val)
    except ValueError:
        return 0.0

def clean_years(val):
    if pd.isna(val): return 0.0
    if isinstance(val, (int, float)): return float(val)
    match = re.search(r'(\d+\.?\d*)', str(val))
    if match: return float(match.group(1))
    return 0.0

def clean_location(loc):
    if pd.isna(loc): return "Unknown"
    # Remove quotes, strip whitespace
    loc_str = str(loc).replace('"', '').replace("'", "").strip()
    
    # Check for Remote (case-insensitive)
    if re.search(r'remote', loc_str, re.IGNORECASE):
        return "Remote"
        
    # Remove state if present (city, state)
    if ',' in loc_str:
        loc_str = loc_str.split(',')[0].strip()
    
    # Title Case (e.g., east hartford -> East Hartford)
    return loc_str.title()

def clean_degrees(degree):
    if pd.isna(degree): return "Unknown"
    degree = str(degree).strip()
    # Standardize Bachelor's
    if re.search(r'bachelor', degree, re.IGNORECASE):
        return "Bachelor's"
    # Standardize Master's
    if re.search(r'master', degree, re.IGNORECASE):
        return "Master's"
    # Standardize Doctorate/PhD
    if re.search(r'phd|doctorate', degree, re.IGNORECASE):
        return "Doctorate"
    return degree

# Define Standard Schema
standard_columns = [
    'Timestamp', 'Survey_Year', 'Business_Unit', 'Business_Function', 'Pay_Grade', 
    'Years_at_Company', 'Years_in_Grade', 'Merit_Percentage', 'Salary', 'Bonus', 
    'Happiness', 'Location', 'Experience_Years', 'Degrees', 'Comments'
]

def process_file(file_path):
    filename = os.path.basename(file_path)
    print(f"Processing {filename}...")
    df = pd.read_csv(file_path)
    
    # Determine Survey Year from filename
    survey_year = "Unknown"
    if "2023" in filename: survey_year = "2023"
    elif "2024" in filename: survey_year = "2024"
    elif "2025" in filename: survey_year = "2025"
    elif "2026" in filename: survey_year = "2026"
    
    # Mapping logic for each year
    new_data = []
    
    for _, row in df.iterrows():
        record = {col: None for col in standard_columns}
        record['Survey_Year'] = survey_year
        record['Timestamp'] = row.get('Timestamp')
        
        # BU and Function column indices
        if "2023" in filename:
            record['Business_Unit'] = clean_business_unit(row.iloc[1])
            record['Business_Function'] = clean_business_function(row.iloc[2])
            record['Pay_Grade'] = clean_pay_grade(row.iloc[3])
            record['Years_at_Company'] = clean_years(row.iloc[4])
            record['Years_in_Grade'] = clean_years(row.iloc[5])
            record['Merit_Percentage'] = clean_percentage(row.iloc[6])
            record['Salary'] = clean_currency(row.iloc[7])
            record['Bonus'] = clean_currency(row.iloc[8])
            record['Happiness'] = row.iloc[9]
        elif "2024" in filename:
            record['Business_Unit'] = clean_business_unit(row.iloc[1])
            record['Pay_Grade'] = clean_pay_grade(row.iloc[2])
            record['Business_Function'] = clean_business_function(row.iloc[3])
            record['Years_at_Company'] = clean_years(row.iloc[4])
            record['Years_in_Grade'] = clean_years(row.iloc[5])
            record['Merit_Percentage'] = clean_percentage(row.iloc[6])
            record['Salary'] = clean_currency(row.iloc[7])
            record['Bonus'] = clean_currency(row.iloc[8])
            record['Happiness'] = row.iloc[9]
            record['Location'] = clean_location(row.iloc[10])
            record['Experience_Years'] = clean_years(row.iloc[11])
        elif "2025" in filename:
            record['Business_Unit'] = clean_business_unit(row.iloc[1])
            record['Location'] = clean_location(row.iloc[2])
            record['Pay_Grade'] = clean_pay_grade(row.iloc[3])
            record['Business_Function'] = clean_business_function(row.iloc[4])
            record['Experience_Years'] = clean_years(row.iloc[5])
            record['Years_at_Company'] = clean_years(row.iloc[6])
            record['Years_in_Grade'] = clean_years(row.iloc[7])
            record['Merit_Percentage'] = clean_percentage(row.iloc[8])
            record['Degrees'] = clean_degrees(row.iloc[9])
            record['Salary'] = clean_currency(row.iloc[10])
            record['Bonus'] = clean_currency(row.iloc[11])
            record['Happiness'] = row.iloc[12]
            record['Comments'] = row.iloc[13] if len(row) > 13 else None
        elif "2026" in filename:
            record['Business_Unit'] = clean_business_unit(row.iloc[1])
            record['Location'] = clean_location(row.iloc[2])
            record['Pay_Grade'] = clean_pay_grade(row.iloc[3])
            record['Business_Function'] = clean_business_function(row.iloc[4])
            record['Experience_Years'] = clean_years(row.iloc[5])
            record['Years_at_Company'] = clean_years(row.iloc[6])
            record['Years_in_Grade'] = clean_years(row.iloc[7])
            record['Merit_Percentage'] = clean_percentage(row.iloc[9])
            record['Degrees'] = clean_degrees(row.iloc[10])
            record['Salary'] = clean_currency(row.iloc[11])
            record['Bonus'] = clean_currency(row.iloc[12])
            record['Happiness'] = row.iloc[13]
            record['Comments'] = row.iloc[14]
            
        new_data.append(record)
    
    return pd.DataFrame(new_data)

# Main Execution
files = glob.glob('Raw Data/*.csv')
all_dfs = []

for f in files:
    df_cleaned = process_file(f)
    all_dfs.append(df_cleaned)

final_df = pd.concat(all_dfs, ignore_index=True)

# --- FILTERING OUTLIERS ---
# Remove merit increases over 100% (likely data entry errors)
# Remove entries for salaries over 800,000
final_df = final_df[
    (final_df['Merit_Percentage'] <= 100) & 
    (final_df['Salary'] <= 800000)
]

# Save cleaned data
output_dir = 'Cleaned Data'
if not os.path.exists(output_dir):
    os.makedirs(output_dir)

output_file = os.path.join(output_dir, 'standardized_compensation_data.csv')
final_df.to_csv(output_file, index=False)
print(f"\nStandardized data saved to {output_file}")
print(f"Total records processed: {len(final_df)}")
