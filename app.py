import streamlit as st
import pandas as pd
import numpy as np
import re, io, datetime

DSM_VERSION = '8.0'
II_F = ['II_Registration_Certificate_Number','II_Tax_Identification_Number','II_FCS_Number','II_Passport_Number','II_Drivers_Licence_ID_Number','II_Drivers_License_Permit_Number','II_Country_ID','II_Country_Issuing_Authority','II_Nationality','II_Country_Of_Issue','II_Refugee_Number','II_Work_Permit_Number']
GS_F = ['GSCAFB_Business_Name','GSCAFB_Trading_Name','GSCAFB_Activity_Description','GSCAFB_Industry_Sector_Code','GSCAFB_Date_Registered','GSCAFB_Business_Type_Code','GSCAFB_Surname','GSCAFB_Forename1','GSCAFB_Forename2','GSCAFB_Forename3','GSCAFB_Gender','GSCAFB_Marital_Status','GSCAFB_Date_of_Birth']
EI_F = ['EI_Employment_Type','EI_Primary_Occupation','EI_Employer_Name','EI_Employee_Number','EI_Employment_Date','EI_Income_Band','EI_Salary_Frequency']
PC_F = ['PCI_Unit_Number','PCI_Building_Name','PCI_Floor_Number','PCI_Plot_or_Street_Number','PCI_LC_or_Street_Name','PCI_Parish','PCI_Suburb','PCI_Village','PCI_County_or_Town','PCI_District','PCI_Region','PCI_PO_Box_Number','PCI_Post_Office_Town','PCI_Country_Code','PCI_Period_At_Address','PCI_Flag_of_Ownership','PCI_Primary_Number_Country_Dialling_Code','PCI_Primary_Number_Telephone_Number','PCI_Other_Number_Country_Dialling_Code','PCI_Other_Number_Telephone_Number','PCI_Mobile_Number_Country_Dialling_Code','PCI_Mobile_Number_Telephone_Number','PCI_Facsimile_Country_Dialling_Code','PCI_Facsimile_Number','PCI_Email_Address','PCI_Web_site','PCI_Latitude','PCI_Longitude']
SC_F = ['SCI_Unit_Number','SCI_Unit_Name','SCI_Floor_Number','SCI_Plot_or_Street_Number','SCI_LC_or_Street_Name','SCI_Parish','SCI_Suburb','SCI_Village','SCI_County_or_Town','SCI_District','SCI_Region','SCI_PO_Box_Number','SCI_Post_Office_Town','SCI_Country_Code','SCI_Period_At_Address','SCI_Flag_for_Ownership','SCI_Primary_Number_Country_Dialling_Code','SCI_Primary_Number_Telephone_Number','SCI_Other_Number_Country_Dialling_Code','SCI_Other_Number_Telephone_Number','SCI_Mobile_Number_Country_Dialling_Code','SCI_Mobile_Number_Telephone_Number','SCI_Facsimile_Country_Dialling_Code','SCI_Facsimile_Number','SCI_Email_Address','SCI_Web_site','SCI_Latitude','SCI_Longitude']

DSM_FIELDS = {
    'PI': ['Record_ID','PI_Identification_Code','Institution_Type','Institution_Name','License_Issuing_Date','License_Number'] + PC_F,
    'IB': ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Branch_Name','Branch_Type','Date_Opened'] + PC_F,
    'CBA': ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Borrowers_Client_Number','Borrower_Classification','Credit_Account_Reference','Credit_Account_Date','Credit_Amount','Credit_Amount_UGX_Equivalent','Facility_Amount_Granted','Credit_Amount_Drawdown','Credit_Amount_Drawdown_UGX_Equivalent','Credit_Account_Type','Group_Identification_Joint_Account_Number','Transaction_Date','Currency','Opening_Balance_Indicator','Maturity_Date','Type_of_Interest','Interest_Calculation_Method','Annual_Interest_Rate_at_Disbursement','Annual_Interest_Rate_at_Reporting','Date_of_First_Payment','Credit_Amortization_Type','Credit_Payment_Frequency','Number_of_Payments','Monthly_Instalment_Amount','Current_Balance_Amount','Current_Balance_Amount_UGX_Equivalent','Current_Balance_Indicator','Last_Payment_Date','Last_Payment_Amount','Credit_Account_Status','Last_Status_Change_Date','Credit_Account_Risk_Classification','Credit_Account_Arrears_Date','Number_of_Days_in_Arrears','Balance_Overdue','Flag_for_Restructured_Credit','Old_Branch_Code','Old_Account_Number','Old_Client_Number','Old_PI_Identification_Code','Credit_Account_Closure_Date','Credit_Account_Closure_Reason','Specific_Provision_Amount','Client_Consent_Flag','Client_Advice_Notice_Flag','Term','Loan_Purpose','Group_Joint_Account_Exposure_Amount','Flag_for_Group','Flag_for_Joint_Account','Mode_of_Restructure','Risk_Classification_Criteria'] + II_F + GS_F + EI_F + PC_F + SC_F + ['Up'],
    'CAP': ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Client_Number','Credit_Application_Reference','Applicant_Classification','Credit_Application_Date','Amount','Currency','Credit_Account_or_Loan_Product_Type','Credit_Application_Status','Last_Status_Change_Date','Credit_Application_Duration','Rejection_Reason','Client_Consent_flag','Group_Identification_Joint_Account_Number','Credit_Amount_Approved','Currency_Approved'] + II_F + GS_F + EI_F + PC_F + SC_F + ['Up'],
    'BC': ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Client_Number','PI_Client_Classification','Cheque_Account_Reference_Number','Cheque_Account_Opened_Date','Cheque_Account_Classification','Cheque_Account_Type','Cheque_Number','Cheque_Amount','Cheque_Currency','Cheque_Bounce_Date','Cheque_Account_Bounce_Reason'] + II_F + GS_F + EI_F + PC_F + SC_F,
    'PIS': ['Record_ID','PI_Identification_Code','Stakeholder_Type','Stakeholder_Category','Shareholder_Percentage'] + II_F + GS_F + EI_F + PC_F + SC_F,
    'BS': ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Borrowers_Client_Number','Stakeholder_Type','Stakeholder_Category','Shareholder_Percentage'] + II_F + GS_F + EI_F + PC_F + SC_F,
    'CMC': ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Borrower_Client_Number','Borrower_Account_Reference','Borrower_Classification','Collateral_Type_Identification','Collateral_Reference_Nr','Collateral_Description','Collateral_Currency','Collateral_Open_Market_Value','Collateral_Forced_Sale_Value','Collateral_Valuation_Expiry_Date','Instrument_of_Claim','Valuation_Date'],
    'CCG': ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Borrower_Client_Number','Borrower_Account_Reference','Guarantor_Classification','Guarantee_Type','Guarantor_Type','Group_Identification_Joint_Account_Number'] + II_F + GS_F + EI_F + PC_F + SC_F,
    'FRA': ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Client_Number','Consumer_Classification','Category_Code','Sub_Category_Code','Incident_Date','Loss_Amount','Currency_Type','Incident_Details','Forensic_Information_Available'] + II_F + GS_F + EI_F + PC_F + SC_F,
}

DS_LABELS = {'PI':'Participating Institution','IB':'Institution Branch','CBA':'Credit Borrower Account','CAP':'Credit Application','BC':'Bounced Cheques','PIS':'PI Stakeholder','BS':'Borrower Stakeholder','CMC':'Collateral - Material','CCG':'Collateral - Guarantor','FRA':'Financial Malpractice'}

def ss(val):
    if val is None: return ''
    if isinstance(val, float) and np.isnan(val): return ''
    return str(val).strip()

def q(val): return '"' + ss(val) + '"'

def build_csv(pi, inst, sub_date, ds_key, rows, fields):
    cre = datetime.date.today().strftime('%Y%m%d')
    hdr = '|'.join(q(x) for x in ['H', pi, inst, sub_date, DSM_VERSION, cre, ds_key])
    lines = [hdr]
    for row in rows:
        vals = ['D'] + [ss(row.get(f, '')) for f in fields[1:]]
        lines.append('|'.join(q(v) for v in vals))
    return '\n'.join(lines)

def normalize_col(c):
    return re.sub(r'[^a-z0-9]', '_', str(c).lower().strip()).strip('_')

def match_columns(src_cols, dsm_cols):
    mapping = {}
    src_norm = {normalize_col(c): c for c in src_cols}
    dsm_norm = {normalize_col(c): c for c in dsm_cols}
    for dn, dc in dsm_norm.items():
        if dn in src_norm:
            mapping[dc] = src_norm[dn]
    for sc in src_cols:
        sn = normalize_col(sc)
        for dn, dc in dsm_norm.items():
            if dc not in mapping and (sn in dn or dn in sn) and len(sn) > 3:
                mapping[dc] = sc
    return mapping

def detect_dataset(sheet_name, cols):
    sn = sheet_name.lower().strip()
    for dk in DSM_FIELDS:
        if sn == dk.lower() or sn.startswith(dk.lower()): return dk
    kw = {'CBA':['loan','credit_account','borrower_account'],'CAP':['application','cap'],'BC':['cheque','bounced'],'CMC':['collateral','cmc'],'CCG':['guarantor','ccg'],'FRA':['fraud','malpractice','fra'],'PIS':['pis','institution_stakeholder'],'BS':['bs','borrower_stakeholder'],'IB':['branch','ib'],'PI':['participating','pi_data']}
    for dk, words in kw.items():
        for w in words:
            if w in sn: return dk
    cn = ' '.join(normalize_col(c) for c in cols)
    if 'credit_account_reference' in cn or 'credit_account_date' in cn: return 'CBA'
    if 'credit_application_reference' in cn: return 'CAP'
    if 'cheque_number' in cn: return 'BC'
    if 'collateral_type' in cn: return 'CMC'
    if 'guarantor_classification' in cn: return 'CCG'
    if 'incident_date' in cn: return 'FRA'
    return None

def map_dataframe(df, ds_key, col_mapping):
    fields = DSM_FIELDS[ds_key]
    rows = []
    for _, row in df.iterrows():
        r = {}
        for dsm_f in fields[1:]:
            src_col = col_mapping.get(dsm_f, '')
            if src_col and src_col in row.index:
                r[dsm_f] = ss(row[src_col])
            else:
                r[dsm_f] = ''
        rows.append(r)
    return rows

def gen_sample(dk, pi):
    fields = DSM_FIELDS[dk]
    rows = []
    today = datetime.date.today().strftime('%Y%m%d')
    mat = (datetime.date.today() + datetime.timedelta(days=365)).strftime('%Y%m%d')
    for n in range(1, 4):
        r = {f: '' for f in fields[1:]}
        r[fields[1]] = pi
        if len(fields) > 2 and 'Branch' in fields[2]: r[fields[2]] = '00' + str(n)
        if dk == 'CBA':
            r['Borrowers_Client_Number'] = 'CLT' + str(n).zfill(4)
            r['Borrower_Classification'] = '0'
            r['Credit_Account_Reference'] = 'LN' + str(n).zfill(6)
            r['Credit_Account_Date'] = today
            r['Credit_Amount'] = str(n * 1000000)
            r['Credit_Account_Type'] = '10'
            r['Transaction_Date'] = today
            r['Currency'] = 'UGX'
            r['Opening_Balance_Indicator'] = '1'
            r['Maturity_Date'] = mat
            r['Type_of_Interest'] = '0'
            r['Interest_Calculation_Method'] = '1'
            r['Annual_Interest_Rate_at_Disbursement'] = '33.60'
            r['Annual_Interest_Rate_at_Reporting'] = '33.60'
            r['Credit_Amortization_Type'] = '0'
            r['Credit_Payment_Frequency'] = '5'
            r['Number_of_Payments'] = str(n)
            r['Current_Balance_Amount'] = str(n * 800000)
            r['Current_Balance_Indicator'] = '0'
            r['Credit_Account_Status'] = '5'
            r['Last_Status_Change_Date'] = today
            r['Credit_Account_Risk_Classification'] = '5'
            r['Flag_for_Restructured_Credit'] = '1'
            r['Client_Consent_Flag'] = 'Y'
            r['Client_Advice_Notice_Flag'] = 'Y'
            r['Term'] = '365'
            r['Loan_Purpose'] = '1207'
            r['Flag_for_Group'] = '1'
            r['Flag_for_Joint_Account'] = '1'
            r['Risk_Classification_Criteria'] = '0'
            r['II_Country_ID'] = 'CM0000' + str(n) + '00X00A'
            r['II_Country_Issuing_Authority'] = 'UG'
            r['II_Nationality'] = 'UG'
            r['II_Country_Of_Issue'] = 'UG'
            r['GSCAFB_Surname'] = 'Surname' + str(n)
            r['GSCAFB_Forename1'] = 'First' + str(n)
            r['GSCAFB_Gender'] = str(n % 2)
            r['PCI_Country_Code'] = 'UG'
            r['PCI_Flag_of_Ownership'] = 'O'
            r['PCI_Region'] = '0'
            r['SCI_Country_Code'] = 'UG'
            r['SCI_Flag_for_Ownership'] = 'O'
            r['SCI_Region'] = '0'
        elif dk == 'CMC':
            r['Borrower_Client_Number'] = 'CLT' + str(n).zfill(4)
            r['Borrower_Account_Reference'] = 'ACC' + str(n).zfill(4)
            r['Borrower_Classification'] = '0'
            r['Collateral_Type_Identification'] = '9'
            r['Collateral_Reference_Nr'] = 'COL' + str(n).zfill(4)
            r['Collateral_Description'] = 'Sample Property'
            r['Collateral_Currency'] = 'UGX'
            r['Collateral_Open_Market_Value'] = str(n * 100000000)
            r['Collateral_Forced_Sale_Value'] = str(n * 70000000)
            r['Collateral_Valuation_Expiry_Date'] = mat
            r['Instrument_of_Claim'] = '6'
            r['Valuation_Date'] = today
        rows.append(r)
    return rows

def main():
    st.set_page_config(page_title='DATAMAP - BOU DSM v8.0', layout='wide')
    st.title('DATAMAP - BOU DSM v8.0 / DVR v6.0')
    st.caption('Upload Excel/CSV. Auto-detect DSM columns. Map, align, export pipe-delimited CSV + Excel.')

    st.sidebar.header('Settings')
    pi = st.sidebar.text_input('PI Code', 'CB999')
    inst = st.sidebar.text_input('Institution Name', 'SAMPLE INSTITUTION LTD')
    sub_dt = st.sidebar.date_input('Submission Date', value=datetime.date.today().replace(day=28))
    sub = sub_dt.strftime('%Y%m%d')
    st.sidebar.warning('Prototype only.')

    st.header('1. Upload File')
    up = st.file_uploader('Upload Excel (.xlsx) or CSV', type=['xlsx', 'xls', 'csv'])
    if not up:
        st.info('Upload a file. If Excel has multiple sheets (CBA, CAP, CCG, CMC etc), each sheet is processed as a separate dataset.')
        return

    is_csv = up.name.endswith('.csv')

    if is_csv:
        df = pd.read_csv(up)
        sheets = {'Sheet1': df}
    else:
        xls = pd.ExcelFile(up)
        sheets = {sn: pd.read_excel(xls, sheet_name=sn) for sn in xls.sheet_names}

    st.success('Loaded ' + str(len(sheets)) + ' sheet(s): ' + ', '.join(sheets.keys()))

    all_results = {}
    all_mappings = {}
    all_unmatched = {}

    for sn, df in sheets.items():
        if df.empty: continue
        first_col = str(df.columns[0]).strip()
        has_hd = False
        if first_col.lower() in ['data', 'record_id', 'h', 'd']:
            has_hd = True
            hd_col = df.columns[0]
            df = df[df[hd_col].astype(str).str.strip() == 'D'].copy()
            df = df.drop(columns=[hd_col], errors='ignore')

        dk = detect_dataset(sn, df.columns.tolist())
        if dk is None:
            st.warning('Sheet "' + sn + '": Could not auto-detect dataset type.')
            dk_opts = list(DSM_FIELDS.keys())
            dk = st.selectbox('Assign dataset for "' + sn + '"', ['(skip)'] + dk_opts, key='ds_' + sn)
            if dk == '(skip)': continue

        fields = DSM_FIELDS[dk]
        col_map = match_columns(df.columns.tolist(), fields[1:])
        matched = set(col_map.keys())
        unmatched_dsm = [f for f in fields[1:] if f not in matched]
        unmatched_src = [c for c in df.columns if c not in col_map.values()]

        all_mappings[sn] = {'dk': dk, 'map': col_map, 'unmatched_dsm': unmatched_dsm, 'unmatched_src': unmatched_src, 'df': df}

    st.header('2. Column Mapping Review')
    for sn, info in all_mappings.items():
        dk = info['dk']
        col_map = info['map']
        unmatched_dsm = info['unmatched_dsm']
        unmatched_src = info['unmatched_src']
        df = info['df']

        with st.expander(sn + ' -> ' + dk + ' (' + DS_LABELS.get(dk, dk) + ') - ' + str(len(col_map)) + '/' + str(len(DSM_FIELDS[dk]) - 1) + ' columns matched'):
            st.markdown('**Auto-matched:** ' + str(len(col_map)) + ' columns')
            if unmatched_dsm:
                st.markdown('**Unmatched DSM fields (' + str(len(unmatched_dsm)) + '):** Assign source columns below')
                src_opts = ['(leave empty)'] + unmatched_src
                for uf in unmatched_dsm[:30]:
                    ch = st.selectbox(dk + ': ' + uf, src_opts, key='map_' + sn + '_' + uf)
                    if ch != '(leave empty)':
                        col_map[uf] = ch
            info['map'] = col_map

    st.header('3. Process and Map')
    if st.button('Map All Sheets', type='primary'):
        for sn, info in all_mappings.items():
            dk = info['dk']
            df = info['df']
            col_map = info['map']
            rows = map_dataframe(df, dk, col_map)
            all_results[dk + '_' + sn] = {'dk': dk, 'sn': sn, 'rows': rows, 'fields': DSM_FIELDS[dk], 'count': len(rows)}

        covered = set(info['dk'] for info in all_mappings.values())
        for dk in DSM_FIELDS:
            if dk not in covered:
                rows = gen_sample(dk, pi)
                all_results[dk + '_sample'] = {'dk': dk, 'sn': dk + ' (3 samples)', 'rows': rows, 'fields': DSM_FIELDS[dk], 'count': 3}

        st.session_state['results'] = all_results
        st.success('All datasets processed!')

    if 'results' not in st.session_state: return
    results = st.session_state['results']

    st.header('4. Results')
    summary = []
    for key, r in results.items():
        summary.append({'Dataset': r['dk'], 'Source': r['sn'], 'Records': r['count'], 'Columns': len(r['fields'])})
    st.dataframe(pd.DataFrame(summary), use_container_width=True)

    st.header('5. Preview')
    for key, r in results.items():
        with st.expander(r['dk'] + ' - ' + r['sn'] + ' (' + str(r['count']) + ' records, ' + str(len(r['fields'])) + ' cols)'):
            prev_data = []
            for row in r['rows'][:5]:
                prev_data.append([row.get(f, '') for f in r['fields'][1:]])
            st.dataframe(pd.DataFrame(prev_data, columns=r['fields'][1:]), use_container_width=True)

    st.header('6. Export')

    st.subheader('Combined Excel Workbook')
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine='openpyxl') as w:
        for key, r in results.items():
            dk = r['dk']
            fields = r['fields']
            data = [[row.get(f, '') for f in fields[1:]] for row in r['rows']]
            df_out = pd.DataFrame(data, columns=fields[1:])
            sheet_label = (dk + '_' + DS_LABELS.get(dk, dk))[:31]
            df_out.to_excel(w, sheet_name=sheet_label, index=False)
        pd.DataFrame(summary).to_excel(w, sheet_name='Summary', index=False)
    fn_all = pi + sub + '_ALL_DATASETS'
    st.download_button('Download ' + fn_all + '.xlsx', buf.getvalue(), fn_all + '.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    st.subheader('Individual CSV Files (pipe-delimited)')
    cols = st.columns(5)
    for i, (key, r) in enumerate(results.items()):
        dk = r['dk']
        fields = r['fields']
        csv_content = build_csv(pi, inst, sub, dk, r['rows'], fields)
        fn = pi + sub + dk
        with cols[i % 5]:
            st.download_button(dk + '.csv', csv_content, fn + '.csv', 'text/csv', key='csv_' + key)

    st.subheader('Individual Excel Files')
    cols2 = st.columns(5)
    for i, (key, r) in enumerate(results.items()):
        dk = r['dk']
        fields = r['fields']
        buf2 = io.BytesIO()
        data = [[row.get(f, '') for f in fields[1:]] for row in r['rows']]
        df_out = pd.DataFrame(data, columns=fields[1:])
        with pd.ExcelWriter(buf2, engine='openpyxl') as w:
            df_out.to_excel(w, sheet_name=dk, index=False)
        fn = pi + sub + dk
        with cols2[i % 5]:
            st.download_button(dk + '.xlsx', buf2.getvalue(), fn + '.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', key='xl_' + key)

if __name__ == '__main__':
    main()
