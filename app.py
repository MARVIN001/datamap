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

def norm(c):
    s = re.sub(r"[^a-z0-9]", "_", str(c).lower().strip())
    s = re.sub(r"_+", "_", s).strip("_")
    return s

def match_columns(src_cols, dsm_cols):
    mapping = {}
    src_n = {}
    for c in src_cols:
        n = norm(c)
        if n not in src_n:
            src_n[n] = c
    dsm_n = {}
    for c in dsm_cols:
        n = norm(c)
        dsm_n[n] = c
    for dn, dc in dsm_n.items():
        if dn in src_n:
            mapping[dc] = src_n[dn]
    alias = {
        'borrowers_client_number': ['borrower_client_number','client_number','borrower_number'],
        'collateral_reference_nr': ['collateral_reference_number','collateral_ref'],
        'borrower_account_reference': ['borrower_account_ref','account_reference'],
        'group_identification_joint_account_number': ['group_identification_joint_account_identification'],
        'ii_drivers_licence_id_number': ['ii_driver_s_licence_id_number','ii_drivers_license_id_number'],
        'ii_drivers_license_permit_number': ['ii_driver_s_license_permit_number'],
        'sci_flag_for_ownership': ['sci_flag_for_ownership','sci_flag_of_ownership'],
        'client_consent_flag': ['client_consent_flag','client_consent_f'],
    }
    for dsm_norm_key, alt_list in alias.items():
        dsm_col = dsm_n.get(dsm_norm_key)
        if dsm_col and dsm_col not in mapping:
            for alt in alt_list:
                if alt in src_n:
                    mapping[dsm_col] = src_n[alt]
                    break
    for dn, dc in dsm_n.items():
        if dc in mapping: continue
        for sn, sc in src_n.items():
            if sc in mapping.values(): continue
            if len(dn) > 4 and len(sn) > 4:
                if dn in sn or sn in dn:
                    mapping[dc] = sc
                    break
    return mapping

def detect_dataset(sheet_name, cols):
    sn = sheet_name.lower().strip()
    for dk in DSM_FIELDS:
        if sn == dk.lower() or sn.startswith(dk.lower() + '_') or sn.startswith(dk.lower() + ' '): return dk
    kw = {'CBA':['loan','credit_borrower','cba'],'CAP':['application','cap_'],'BC':['cheque','bounced','bc_'],'CMC':['collateral','cmc'],'CCG':['guarantor','ccg'],'FRA':['fraud','malpractice','fra'],'PIS':['pis','institution_stakeholder'],'BS':['bs_','borrower_stakeholder'],'IB':['branch','ib_'],'PI':['participating','pi_data']}
    for dk, words in kw.items():
        for w in words:
            if w in sn: return dk
    cn = ' '.join(norm(c) for c in cols)
    if 'credit_account_reference' in cn or 'credit_account_date' in cn: return 'CBA'
    if 'credit_application_reference' in cn: return 'CAP'
    if 'cheque_number' in cn: return 'BC'
    if 'collateral_type' in cn or 'collateral_reference' in cn: return 'CMC'
    if 'guarantor_classification' in cn: return 'CCG'
    if 'incident_date' in cn or 'forensic' in cn: return 'FRA'
    return None

def map_df_to_dsm(df, dk, col_map):
    fields = DSM_FIELDS[dk]
    out_rows = []
    for _, row in df.iterrows():
        vals = []
        for f in fields:
            if f == 'Record_ID':
                vals.append('D')
            elif f in col_map and col_map[f] in row.index:
                vals.append(ss(row[col_map[f]]))
            else:
                vals.append('')
        out_rows.append(vals)
    return out_rows

def build_csv(pi, inst, sub, dk, mapped_rows, fields):
    cre = datetime.date.today().strftime('%Y%m%d')
    hdr = '|'.join(q(x) for x in ['H', pi, inst, sub, DSM_VERSION, cre, dk])
    lines = [hdr]
    for row in mapped_rows:
        lines.append('|'.join(q(v) for v in row))
    return '\n'.join(lines)

def build_xlsx(mapped_rows, fields, dk):
    df = pd.DataFrame(mapped_rows, columns=fields)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine='openpyxl') as w:
        df.to_excel(w, sheet_name=dk, index=False)
    return buf.getvalue()

def gen_sample(dk, pi):
    fields = DSM_FIELDS[dk]
    rows = []
    today = datetime.date.today().strftime('%Y%m%d')
    mat = (datetime.date.today() + datetime.timedelta(days=365)).strftime('%Y%m%d')
    for n in range(1, 4):
        r = [''] * len(fields)
        r[0] = 'D'
        r[1] = pi
        if len(fields) > 2 and 'Branch' in fields[2]: r[2] = '00' + str(n)
        if dk == 'CBA':
            r[3]='CLT'+str(n).zfill(4); r[4]='0'; r[5]='LN'+str(n).zfill(6); r[6]=today; r[7]=str(n*1000000); r[12]='10'; r[14]=today; r[15]='UGX'; r[16]='1'; r[17]=mat; r[18]='0'; r[19]='1'; r[20]='33.60'; r[21]='33.60'; r[23]='0'; r[24]='5'; r[25]=str(n); r[27]=str(n*800000); r[29]='0'; r[32]='5'; r[33]=today; r[34]='5'; r[38]='1'; r[46]='Y'; r[47]='Y'; r[48]='365'; r[49]='1207'; r[51]='1'; r[52]='1'; r[54]='0'
        elif dk == 'CMC':
            r[3]='CLT'+str(n).zfill(4); r[4]='ACC'+str(n).zfill(4); r[5]='0'; r[6]='9'; r[7]='COL'+str(n).zfill(4); r[8]='Sample Property'; r[9]='UGX'; r[10]=str(n*100000000); r[11]=str(n*70000000); r[12]=mat; r[13]='6'; r[14]=today
        elif dk == 'CAP':
            r[3]='CLT'+str(n).zfill(4); r[4]='APP'+str(n).zfill(6); r[5]='0'; r[6]=today; r[7]=str(n*500000); r[8]='UGX'; r[9]='10'; r[10]='0'; r[11]=today; r[14]='Y'; r[16]=str(n*500000); r[17]='UGX'
        elif dk == 'CCG':
            r[3]='CLT'+str(n).zfill(4); r[4]='ACC'+str(n).zfill(4); r[5]='0'; r[6]='0'; r[7]='0'
        rows.append(r)
    return rows

def main():
    st.set_page_config(page_title='DATAMAP - BOU DSM v8.0', layout='wide')
    st.title('DATAMAP - BOU DSM v8.0 / DVR v6.0')
    st.caption('Upload data. Auto-detect and map columns to DSM format. Export pipe-delimited CSV + Excel with data properly aligned.')

    st.sidebar.header('Settings')
    pi = st.sidebar.text_input('PI Code', 'CB999')
    inst = st.sidebar.text_input('Institution Name', 'SAMPLE INSTITUTION LTD')
    sub_dt = st.sidebar.date_input('Submission Date', value=datetime.date.today().replace(day=28))
    sub = sub_dt.strftime('%Y%m%d')
    st.sidebar.markdown('---')
    st.sidebar.markdown('**DSM v8.0 Column Counts**')
    for dk, f in DSM_FIELDS.items():
        st.sidebar.text(dk + ': ' + str(len(f)) + ' cols')
    st.sidebar.warning('Prototype only.')

    up = st.file_uploader('Upload Excel (.xlsx) or CSV', type=['xlsx', 'xls', 'csv'])
    if not up:
        st.info('Upload a file to begin. Multi-sheet Excel workbooks are supported - each sheet becomes a dataset.')
        return

    if up.name.endswith('.csv'):
        sheets = {'Sheet1': pd.read_csv(up)}
    else:
        xls = pd.ExcelFile(up)
        sheets = {sn: pd.read_excel(xls, sheet_name=sn) for sn in xls.sheet_names}

    st.success('File: ' + up.name + ' | Sheets: ' + ', '.join(sheets.keys()))

    proc = {}
    for sn, raw_df in sheets.items():
        if raw_df.empty: continue
        df = raw_df.copy()
        fc = str(df.columns[0]).strip().lower()
        if fc in ['data', 'record_id', 'h', 'd', 'record']:
            hd_col = df.columns[0]
            df = df[df[hd_col].astype(str).str.strip().str.upper() == 'D'].copy()
            df = df.drop(columns=[hd_col], errors='ignore')
            df = df.reset_index(drop=True)

        dk = detect_dataset(sn, df.columns.tolist())

        if dk is None:
            st.warning('Sheet "' + sn + '": Cannot auto-detect dataset.')
            dk = st.selectbox('Assign dataset for "' + sn + '"', ['(skip)'] + list(DSM_FIELDS.keys()), key='pick_' + sn)
            if dk == '(skip)': continue

        fields = DSM_FIELDS[dk]
        data_fields = fields[1:]
        col_map = match_columns(df.columns.tolist(), data_fields)

        proc[sn] = {'dk': dk, 'df': df, 'map': col_map, 'fields': fields}

    if not proc:
        st.warning('No processable sheets found.')
        return

    st.header('Column Mapping')
    for sn, p in proc.items():
        dk = p['dk']
        df = p['df']
        col_map = p['map']
        fields = p['fields']
        data_fields = fields[1:]
        matched_count = len(col_map)
        total_count = len(data_fields)
        unmatched_dsm = [f for f in data_fields if f not in col_map]
        unused_src = [c for c in df.columns if c not in col_map.values()]

        with st.expander(sn + ' -> ' + dk + ' | Matched: ' + str(matched_count) + '/' + str(total_count), expanded=True):
            if matched_count == total_count:
                st.success('All ' + str(total_count) + ' DSM columns matched!')
            else:
                st.info(str(matched_count) + ' auto-matched. ' + str(len(unmatched_dsm)) + ' need manual mapping.')

            st.markdown('**Matched columns:**')
            match_data = [{'DSM Field': dsm, 'Source Column': src} for dsm, src in col_map.items()]
            if match_data:
                st.dataframe(pd.DataFrame(match_data), use_container_width=True, height=min(300, len(match_data) * 35 + 50))

            if unmatched_dsm:
                st.markdown('**Unmatched DSM fields - assign source columns:**')
                src_opts = ['(leave empty)'] + unused_src
                for uf in unmatched_dsm:
                    ch = st.selectbox(dk + ': ' + uf, src_opts, key='m_' + sn + '_' + uf)
                    if ch != '(leave empty)':
                        col_map[uf] = ch

            p['map'] = col_map

            st.markdown('**Source data preview (first 5 rows):**')
            st.dataframe(df.head(5), use_container_width=True)

    st.header('Process')
    if st.button('Map and Generate Output', type='primary'):
        results = {}
        prog = st.progress(0)
        items = list(proc.items())

        for i, (sn, p) in enumerate(items):
            dk = p['dk']
            df = p['df']
            col_map = p['map']
            fields = p['fields']
            mapped = map_df_to_dsm(df, dk, col_map)
            results[dk] = {'sn': sn, 'rows': mapped, 'fields': fields, 'map': col_map}
            prog.progress((i + 1) / len(items))

        covered = set(results.keys())
        for dk in DSM_FIELDS:
            if dk not in covered:
                results[dk] = {'sn': '(3 samples)', 'rows': gen_sample(dk, pi), 'fields': DSM_FIELDS[dk], 'map': {}}

        st.session_state['res'] = results
        st.success('Done! All datasets mapped.')

    if 'res' not in st.session_state: return
    results = st.session_state['res']

    st.header('Output Summary')
    summ = []
    for dk in DSM_FIELDS:
        if dk in results:
            r = results[dk]
            summ.append({'Dataset': dk, 'Name': DS_LABELS.get(dk, dk), 'Source': r['sn'], 'Records': len(r['rows']), 'Columns': len(r['fields']), 'Mapped Cols': len(r['map'])})
    st.dataframe(pd.DataFrame(summ), use_container_width=True)

    st.header('Data Preview')
    for dk in DSM_FIELDS:
        if dk not in results: continue
        r = results[dk]
        with st.expander(dk + ' - ' + DS_LABELS.get(dk, dk) + ' (' + str(len(r['rows'])) + ' records)'):
            prev = pd.DataFrame(r['rows'][:10], columns=r['fields'])
            st.dataframe(prev, use_container_width=True)
            csv_prev = build_csv(pi, inst, sub, dk, r['rows'][:3], r['fields'])
            st.markdown('**CSV format preview:**')
            st.code(csv_prev, language=None)

    st.header('Export')
    c1, c2 = st.columns(2)

    with c1:
        st.subheader('Combined Excel')
        buf = io.BytesIO()
        with pd.ExcelWriter(buf, engine='openpyxl') as w:
            for dk in DSM_FIELDS:
                if dk not in results: continue
                r = results[dk]
                df_out = pd.DataFrame(r['rows'], columns=r['fields'])
                lbl = (dk + '_' + DS_LABELS.get(dk, dk))[:31]
                df_out.to_excel(w, sheet_name=lbl, index=False)
            pd.DataFrame(summ).to_excel(w, sheet_name='Summary', index=False)
        fn = pi + sub + '_ALL'
        st.download_button('Download ' + fn + '.xlsx', buf.getvalue(), fn + '.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    with c2:
        st.subheader('Combined CSV (all datasets)')
        all_csv = ''
        for dk in DSM_FIELDS:
            if dk not in results: continue
            r = results[dk]
            all_csv += '--- ' + dk + ' ---\n'
            all_csv += build_csv(pi, inst, sub, dk, r['rows'], r['fields']) + '\n\n'
        st.download_button('Download ALL.csv', all_csv, pi + sub + '_ALL.csv', 'text/csv')

    st.subheader('Individual Files')
    cols_csv = st.columns(5)
    for i, dk in enumerate(DSM_FIELDS):
        if dk not in results: continue
        r = results[dk]
        fn = pi + sub + dk
        csv_data = build_csv(pi, inst, sub, dk, r['rows'], r['fields'])
        with cols_csv[i % 5]:
            st.download_button(dk + '.csv', csv_data, fn + '.csv', 'text/csv', key='c_' + dk)

    cols_xl = st.columns(5)
    for i, dk in enumerate(DSM_FIELDS):
        if dk not in results: continue
        r = results[dk]
        fn = pi + sub + dk
        xl_data = build_xlsx(r['rows'], r['fields'], dk)
        with cols_xl[i % 5]:
            st.download_button(dk + '.xlsx', xl_data, fn + '.xlsx', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet', key='x_' + dk)

if __name__ == '__main__':
    main()
