import streamlit as st
import pandas as pd
import numpy as np
import re, io, datetime

DSM_VERSION = '8.0'

# DSM field definitions - exact order from DSM v8.0
II = ['II_Registration_Certificate_Number','II_Tax_Identification_Number','II_FCS_Number','II_Passport_Number','II_Drivers_Licence_ID_Number','II_Drivers_License_Permit_Number','II_Country_ID','II_Country_Issuing_Authority','II_Nationality','II_Country_Of_Issue','II_Refugee_Number','II_Work_Permit_Number']
GS = ['GSCAFB_Business_Name','GSCAFB_Trading_Name','GSCAFB_Activity_Description','GSCAFB_Industry_Sector_Code','GSCAFB_Date_Registered','GSCAFB_Business_Type_Code','GSCAFB_Surname','GSCAFB_Forename1','GSCAFB_Forename2','GSCAFB_Forename3','GSCAFB_Gender','GSCAFB_Marital_Status','GSCAFB_Date_of_Birth']
EI = ['EI_Employment_Type','EI_Primary_Occupation','EI_Employer_Name','EI_Employee_Number','EI_Employment_Date','EI_Income_Band','EI_Salary_Frequency']
PC = ['PCI_Unit_Number','PCI_Building_Name','PCI_Floor_Number','PCI_Plot_or_Street_Number','PCI_LC_or_Street_Name','PCI_Parish','PCI_Suburb','PCI_Village','PCI_County_or_Town','PCI_District','PCI_Region','PCI_PO_Box_Number','PCI_Post_Office_Town','PCI_Country_Code','PCI_Period_At_Address','PCI_Flag_of_Ownership','PCI_Primary_Number_Country_Dialling_Code','PCI_Primary_Number_Telephone_Number','PCI_Other_Number_Country_Dialling_Code','PCI_Other_Number_Telephone_Number','PCI_Mobile_Number_Country_Dialling_Code','PCI_Mobile_Number_Telephone_Number','PCI_Facsimile_Country_Dialling_Code','PCI_Facsimile_Number','PCI_Email_Address','PCI_Web_site','PCI_Latitude','PCI_Longitude']
SC = ['SCI_Unit_Number','SCI_Unit_Name','SCI_Floor_Number','SCI_Plot_or_Street_Number','SCI_LC_or_Street_Name','SCI_Parish','SCI_Suburb','SCI_Village','SCI_County_or_Town','SCI_District','SCI_Region','SCI_PO_Box_Number','SCI_Post_Office_Town','SCI_Country_Code','SCI_Period_At_Address','SCI_Flag_for_Ownership','SCI_Primary_Number_Country_Dialling_Code','SCI_Primary_Number_Telephone_Number','SCI_Other_Number_Country_Dialling_Code','SCI_Other_Number_Telephone_Number','SCI_Mobile_Number_Country_Dialling_Code','SCI_Mobile_Number_Telephone_Number','SCI_Facsimile_Country_Dialling_Code','SCI_Facsimile_Number','SCI_Email_Address','SCI_Web_site','SCI_Latitude','SCI_Longitude']

# Exact DSM column order per dataset (excluding Record_ID which is always first)
DSM = {
'CBA': ['PI_Identification_Code','Branch_Identification_Code','Borrowers_Client_Number','Borrower_Classification','Credit_Account_Reference','Credit_Account_Date','Credit_Amount','Credit_Amount_UGX_Equivalent','Facility_Amount_Granted','Credit_Amount_Drawdown','Credit_Amount_Drawdown_UGX_Equivalent','Credit_Account_Type','Group_Identification_Joint_Account_Number','Transaction_Date','Currency','Opening_Balance_Indicator','Maturity_Date','Type_of_Interest','Interest_Calculation_Method','Annual_Interest_Rate_at_Disbursement','Annual_Interest_Rate_at_Reporting','Date_of_First_Payment','Credit_Amortization_Type','Credit_Payment_Frequency','Number_of_Payments','Monthly_Instalment_Amount','Current_Balance_Amount','Current_Balance_Amount_UGX_Equivalent','Current_Balance_Indicator','Last_Payment_Date','Last_Payment_Amount','Credit_Account_Status','Last_Status_Change_Date','Credit_Account_Risk_Classification','Credit_Account_Arrears_Date','Number_of_Days_in_Arrears','Balance_Overdue','Flag_for_Restructured_Credit','Old_Branch_Code','Old_Account_Number','Old_Client_Number','Old_PI_Identification_Code','Credit_Account_Closure_Date','Credit_Account_Closure_Reason','Specific_Provision_Amount','Client_Consent_Flag','Client_Advice_Notice_Flag','Term','Loan_Purpose','Group_Joint_Account_Exposure_Amount','Flag_for_Group','Flag_for_Joint_Account','Mode_of_Restructure','Risk_Classification_Criteria']+II+GS+EI+PC+SC+['Up'],
'CAP': ['PI_Identification_Code','Branch_Identification_Code','Client_Number','Credit_Application_Reference','Applicant_Classification','Credit_Application_Date','Amount','Currency','Credit_Account_or_Loan_Product_Type','Credit_Application_Status','Last_Status_Change_Date','Credit_Application_Duration','Rejection_Reason','Client_Consent_flag','Group_Identification_Joint_Account_Number','Credit_Amount_Approved','Currency_Approved']+II+GS+EI+PC+SC+['Up'],
'BC': ['PI_Identification_Code','Branch_Identification_Code','Client_Number','PI_Client_Classification','Cheque_Account_Reference_Number','Cheque_Account_Opened_Date','Cheque_Account_Classification','Cheque_Account_Type','Cheque_Number','Cheque_Amount','Cheque_Currency','Cheque_Bounce_Date','Cheque_Account_Bounce_Reason']+II+GS+EI+PC+SC,
'PIS': ['PI_Identification_Code','Stakeholder_Type','Stakeholder_Category','Shareholder_Percentage']+II+GS+EI+PC+SC,
'BS': ['PI_Identification_Code','Branch_Identification_Code','Borrowers_Client_Number','Stakeholder_Type','Stakeholder_Category','Shareholder_Percentage']+II+GS+EI+PC+SC,
'CMC': ['PI_Identification_Code','Branch_Identification_Code','Borrower_Client_Number','Borrower_Account_Reference','Borrower_Classification','Collateral_Type_Identification','Collateral_Reference_Nr','Collateral_Description','Collateral_Currency','Collateral_Open_Market_Value','Collateral_Forced_Sale_Value','Collateral_Valuation_Expiry_Date','Instrument_of_Claim','Valuation_Date'],
'CCG': ['PI_Identification_Code','Branch_Identification_Code','Borrower_Client_Number','Borrower_Account_Reference','Guarantor_Classification','Guarantee_Type','Guarantor_Type','Group_Identification_Joint_Account_Number']+II+GS+EI+PC+SC,
'FRA': ['PI_Identification_Code','Branch_Identification_Code','Client_Number','Consumer_Classification','Category_Code','Sub_Category_Code','Incident_Date','Loss_Amount','Currency_Type','Incident_Details','Forensic_Information_Available']+II+GS+EI+PC+SC,
'PI': ['PI_Identification_Code','Institution_Type','Institution_Name','License_Issuing_Date','License_Number']+PC,
'IB': ['PI_Identification_Code','Branch_Identification_Code','Branch_Name','Branch_Type','Date_Opened']+PC,
}

LABELS = {'PI':'Participating Institution','IB':'Institution Branch','CBA':'Credit Borrower Account','CAP':'Credit Application','BC':'Bounced Cheques','PIS':'PI Stakeholder','BS':'Borrower Stakeholder','CMC':'Collateral Material','CCG':'Collateral Guarantor','FRA':'Financial Malpractice'}

def ss(v):
    if v is None: return ''
    if isinstance(v, float) and np.isnan(v): return ''
    return str(v).strip()

def q(v): return '"'+ss(v)+'"'

def norm(c):
    return re.sub(r'_+','_',re.sub(r'[^a-z0-9]','_',str(c).lower().strip())).strip('_')

# Build a lookup: normalized name -> DSM field name
# Also add known aliases
ALIASES = {
    'borrower_client_number':'Borrowers_Client_Number',
    'borrowers_client_number':'Borrowers_Client_Number',
    'borrower_s_client_number':'Borrowers_Client_Number',
    'collateral_reference_nr':'Collateral_Reference_Nr',
    'collateral_reference_number':'Collateral_Reference_Nr',
    'ii_driver_s_licence_id_number':'II_Drivers_Licence_ID_Number',
    'ii_drivers_licence_id_number':'II_Drivers_Licence_ID_Number',
    'ii_driver_s_license_permit_number':'II_Drivers_License_Permit_Number',
    'ii_drivers_license_permit_number':'II_Drivers_License_Permit_Number',
    'sci_flag_for_ownership':'SCI_Flag_for_Ownership',
    'sci_flag_of_ownership':'SCI_Flag_for_Ownership',
    'group_identification_joint_account_identification':'Group_Identification_Joint_Account_Number',
    'group_identification_joint_account_number':'Group_Identification_Joint_Account_Number',
    'client_consent_f':'Client_Consent_flag',
    'client_consent_flag':'Client_Consent_Flag',
    'up':'Up',
}

def find_source_col(dsm_field, src_cols, src_norm_map):
    dn = norm(dsm_field)
    # Exact normalized match
    if dn in src_norm_map:
        return src_norm_map[dn]
    # Check aliases
    for alias_norm, canon in ALIASES.items():
        if norm(canon) == dn or canon == dsm_field:
            if alias_norm in src_norm_map:
                return src_norm_map[alias_norm]
    # Check if DSM norm is alias itself
    if dn in ALIASES:
        canon_norm = norm(ALIASES[dn])
        if canon_norm in src_norm_map:
            return src_norm_map[canon_norm]
    return None

def detect_ds(sheet_name, cols):
    sn = sheet_name.lower().strip().replace(' ','_')
    for dk in DSM:
        if sn == dk.lower() or sn.startswith(dk.lower()+'_') or sn.startswith(dk.lower()+' '): return dk
    tokens = {'cba':'CBA','cap':'CAP','bc':'BC','cmc':'CMC','ccg':'CCG','fra':'FRA','pis':'PIS','bs':'BS','ib':'IB','pi':'PI',
              'loan':'CBA','credit_borrower':'CBA','application':'CAP','cheque':'BC','bounced':'BC',
              'collateral':'CMC','guarantor':'CCG','fraud':'FRA','malpractice':'FRA','stakeholder':'PIS','branch':'IB'}
    for t,dk in tokens.items():
        if t in sn: return dk
    cn = ' '.join(norm(c) for c in cols)
    if 'credit_account_reference' in cn: return 'CBA'
    if 'credit_application_reference' in cn: return 'CAP'
    if 'cheque_number' in cn: return 'BC'
    if 'collateral_type' in cn: return 'CMC'
    if 'guarantor_classification' in cn: return 'CCG'
    if 'incident_date' in cn: return 'FRA'
    return None

def main():
    st.set_page_config(page_title='DATAMAP',layout='wide')
    st.title('DATAMAP - BOU DSM v8.0 / DVR v6.0')

    # Settings
    st.sidebar.header('Settings')
    pi_code = st.sidebar.text_input('PI Code','CB999')
    pi_name = st.sidebar.text_input('Institution Name','SAMPLE INSTITUTION LTD')
    sub_dt = st.sidebar.date_input('Submission Date',value=datetime.date.today().replace(day=28))
    sub = sub_dt.strftime('%Y%m%d')
    cre = datetime.date.today().strftime('%Y%m%d')
    st.sidebar.markdown('---')
    for dk,f in DSM.items():
        st.sidebar.text(dk+': '+str(len(f)+1)+' cols (incl D)')
    st.sidebar.warning('Prototype - verify before submission')

    # Upload
    up = st.file_uploader('Upload Excel or CSV',type=['xlsx','xls','csv'])
    if not up:
        st.info('Upload a file. Each Excel sheet = one dataset. Sheet names like CBA_sample_data, CAP_sample_data etc are auto-detected.')
        return

    # Read sheets
    if up.name.endswith('.csv'):
        sheets = {'Sheet1': pd.read_csv(up)}
    else:
        xls = pd.ExcelFile(up)
        sheets = {}
        for sn in xls.sheet_names:
            sheets[sn] = pd.read_excel(xls, sheet_name=sn)

    st.success('Loaded: '+up.name+' | '+str(len(sheets))+' sheet(s): '+', '.join(sheets.keys()))

    # Process each sheet
    if st.button('Process All Sheets',type='primary'):
        results = {}
        log = []

        for sn, raw in sheets.items():
            if raw.empty:
                log.append(sn+': empty, skipped')
                continue

            df = raw.copy()

            # Strip H/D record column if present
            fc = str(df.columns[0]).strip().lower()
            if fc in ['data','record_id','h','d','record','type']:
                hd_col = df.columns[0]
                # Keep only D rows
                df = df[df[hd_col].astype(str).str.strip().str.upper()=='D'].copy()
                df = df.drop(columns=[hd_col]).reset_index(drop=True)
                if df.empty:
                    log.append(sn+': no D rows found, skipped')
                    continue

            # Detect dataset
            dk = detect_ds(sn, df.columns.tolist())
            if dk is None:
                log.append(sn+': could not detect dataset, skipped')
                continue

            dsm_fields = DSM[dk]

            # Build source normalized lookup
            src_norm = {}
            for c in df.columns:
                n = norm(c)
                if n not in src_norm:
                    src_norm[n] = c

            # Match each DSM field to a source column
            col_map = {}
            for dsm_f in dsm_fields:
                src_col = find_source_col(dsm_f, df.columns.tolist(), src_norm)
                if src_col:
                    col_map[dsm_f] = src_col

            matched = len(col_map)
            total = len(dsm_fields)

            # Build output dataframe: DSM columns in exact order, data filled where matched
            out_rows = []
            for _, row in df.iterrows():
                out_row = ['D']  # Record_ID
                for dsm_f in dsm_fields:
                    if dsm_f in col_map:
                        out_row.append(ss(row[col_map[dsm_f]]))
                    else:
                        out_row.append('')
                out_rows.append(out_row)

            out_cols = ['Record_ID'] + dsm_fields
            results[dk] = {'sn':sn,'rows':out_rows,'cols':out_cols,'matched':matched,'total':total,'map':col_map}
            log.append(sn+' -> '+dk+': '+str(len(out_rows))+' records, '+str(matched)+'/'+str(total)+' cols matched')

        # Generate samples for missing datasets
        for dk in DSM:
            if dk not in results:
                dsm_fields = DSM[dk]
                out_cols = ['Record_ID'] + dsm_fields
                sample_rows = []
                for n in range(1,4):
                    r = ['D'] + ['']*len(dsm_fields)
                    r[1] = pi_code  # PI code
                    sample_rows.append(r)
                results[dk] = {'sn':'(3 blank samples)','rows':sample_rows,'cols':out_cols,'matched':0,'total':len(dsm_fields),'map':{}}
                log.append(dk+': no source sheet, 3 blank samples generated')

        st.session_state['results'] = results
        st.session_state['log'] = log

    if 'results' not in st.session_state: return
    results = st.session_state['results']
    log = st.session_state['log']

    # Show processing log
    st.header('Processing Log')
    for l in log:
        st.text(l)

    # Show mapping details
    st.header('Column Mapping Details')
    for dk in DSM:
        if dk not in results: continue
        r = results[dk]
        with st.expander(dk+' - '+LABELS.get(dk,dk)+' | Source: '+r['sn']+' | '+str(r['matched'])+'/'+str(r['total'])+' matched'):
            if r['map']:
                md = [{'DSM Column':d,'Source Column':s} for d,s in r['map'].items()]
                st.dataframe(pd.DataFrame(md),use_container_width=True)
            unm = [f for f in DSM[dk] if f not in r['map']]
            if unm:
                st.markdown('**Unmatched (blank in output):** '+', '.join(unm[:20]))
                if len(unm)>20: st.text('...and '+str(len(unm)-20)+' more')

    # Preview
    st.header('Output Preview')
    for dk in DSM:
        if dk not in results: continue
        r = results[dk]
        with st.expander(dk+' ('+str(len(r['rows']))+' rows x '+str(len(r['cols']))+' cols)'):
            st.dataframe(pd.DataFrame(r['rows'][:10],columns=r['cols']),use_container_width=True)

    # Export
    st.header('Export')

    # Build file name base
    fn_base = pi_code + sub

    # Combined Excel
    st.subheader('Combined Workbook')
    buf = io.BytesIO()
    with pd.ExcelWriter(buf,engine='openpyxl') as w:
        for dk in DSM:
            if dk not in results: continue
            r = results[dk]
            df_out = pd.DataFrame(r['rows'],columns=r['cols'])
            lbl = dk
            df_out.to_excel(w,sheet_name=lbl,index=False)
    st.download_button('Download '+fn_base+'_ALL.xlsx',buf.getvalue(),fn_base+'_ALL.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    # Individual CSVs - pipe delimited with header
    st.subheader('Individual CSV Files (pipe-delimited)')
    cc = st.columns(5)
    for i,dk in enumerate(DSM):
        if dk not in results: continue
        r = results[dk]
        # Header line
        hdr = '|'.join(q(x) for x in ['H',pi_code,pi_name,sub,DSM_VERSION,cre,dk])
        # Data lines
        lines = [hdr]
        for row in r['rows']:
            lines.append('|'.join(q(v) for v in row))
        csv_text = '\n'.join(lines)
        fn = fn_base + dk + '.csv'
        with cc[i%5]:
            st.download_button(dk+'.csv',csv_text,fn,'text/csv',key='c_'+dk)

    # Individual Excel files
    st.subheader('Individual Excel Files')
    xc = st.columns(5)
    for i,dk in enumerate(DSM):
        if dk not in results: continue
        r = results[dk]
        b = io.BytesIO()
        df_out = pd.DataFrame(r['rows'],columns=r['cols'])
        with pd.ExcelWriter(b,engine='openpyxl') as w:
            df_out.to_excel(w,sheet_name=dk,index=False)
        fn = fn_base + dk + '.xlsx'
        with xc[i%5]:
            st.download_button(dk+'.xlsx',b.getvalue(),fn,'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',key='x_'+dk)

if __name__=='__main__': main()
