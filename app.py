import streamlit as st
import pandas as pd
import numpy as np
import re, io, datetime
from difflib import SequenceMatcher

DSM_VERSION = '8.0'

II = ['II_Registration_Certificate_Number','II_Tax_Identification_Number','II_FCS_Number','II_Passport_Number','II_Drivers_Licence_ID_Number','II_Drivers_License_Permit_Number','II_Country_ID','II_Country_Issuing_Authority','II_Nationality','II_Country_Of_Issue','II_Refugee_Number','II_Work_Permit_Number']
GS = ['GSCAFB_Business_Name','GSCAFB_Trading_Name','GSCAFB_Activity_Description','GSCAFB_Industry_Sector_Code','GSCAFB_Date_Registered','GSCAFB_Business_Type_Code','GSCAFB_Surname','GSCAFB_Forename1','GSCAFB_Forename2','GSCAFB_Forename3','GSCAFB_Gender','GSCAFB_Marital_Status','GSCAFB_Date_of_Birth']
EI = ['EI_Employment_Type','EI_Primary_Occupation','EI_Employer_Name','EI_Employee_Number','EI_Employment_Date','EI_Income_Band','EI_Salary_Frequency']
PC = ['PCI_Unit_Number','PCI_Building_Name','PCI_Floor_Number','PCI_Plot_or_Street_Number','PCI_LC_or_Street_Name','PCI_Parish','PCI_Suburb','PCI_Village','PCI_County_or_Town','PCI_District','PCI_Region','PCI_PO_Box_Number','PCI_Post_Office_Town','PCI_Country_Code','PCI_Period_At_Address','PCI_Flag_of_Ownership','PCI_Primary_Number_Country_Dialling_Code','PCI_Primary_Number_Telephone_Number','PCI_Other_Number_Country_Dialling_Code','PCI_Other_Number_Telephone_Number','PCI_Mobile_Number_Country_Dialling_Code','PCI_Mobile_Number_Telephone_Number','PCI_Facsimile_Country_Dialling_Code','PCI_Facsimile_Number','PCI_Email_Address','PCI_Web_site','PCI_Latitude','PCI_Longitude']
SC = ['SCI_Unit_Number','SCI_Unit_Name','SCI_Floor_Number','SCI_Plot_or_Street_Number','SCI_LC_or_Street_Name','SCI_Parish','SCI_Suburb','SCI_Village','SCI_County_or_Town','SCI_District','SCI_Region','SCI_PO_Box_Number','SCI_Post_Office_Town','SCI_Country_Code','SCI_Period_At_Address','SCI_Flag_for_Ownership','SCI_Primary_Number_Country_Dialling_Code','SCI_Primary_Number_Telephone_Number','SCI_Other_Number_Country_Dialling_Code','SCI_Other_Number_Telephone_Number','SCI_Mobile_Number_Country_Dialling_Code','SCI_Mobile_Number_Telephone_Number','SCI_Facsimile_Country_Dialling_Code','SCI_Facsimile_Number','SCI_Email_Address','SCI_Web_site','SCI_Latitude','SCI_Longitude']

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

EXPAND = {"pay't":"payment","payt":"payment","amt":"amount","no":"number","nr":"number","num":"number","ref":"reference","freq":"frequency","id":"identification","info":"information","tel":"telephone","mob":"mobile","fax":"facsimile","desc":"description","cert":"certificate","reg":"registration","cls":"classification","stat":"status","dt":"date","bal":"balance","int":"interest","calc":"calculation","disb":"disbursement","instl":"instalment","instal":"instalment","prov":"provision","clos":"closure","reas":"reason","own":"ownership","dial":"dialling","borr":"borrower","guar":"guarantor","coll":"collateral","val":"valuation","mkt":"market","frc":"forced","exp":"expiry","employ":"employment","occ":"occupation","emp":"employer","sal":"salary","inc":"income"}

def ss(v):
    if v is None: return ''
    if isinstance(v, float) and np.isnan(v): return ''
    return str(v).strip()

def q(v): return '"'+ss(v)+'"'

def expand_text(t):
    t = re.sub(r"[^a-z0-9\s]"," ",t.lower())
    return ' '.join(EXPAND.get(w,w) for w in t.split())

def norm(c):
    return re.sub(r'\s+','_',expand_text(str(c))).strip('_')

def smart_match(src_cols, dsm_fields):
    mapping = {}
    used = set()
    src_map = {}
    for c in src_cols:
        n = norm(c)
        if n not in src_map: src_map[n] = c
    dsm_norms = {f: norm(f) for f in dsm_fields}

    # Pass 1: exact
    for f in dsm_fields:
        dn = dsm_norms[f]
        if dn in src_map and src_map[dn] not in used:
            mapping[f] = src_map[dn]; used.add(src_map[dn])

    # Pass 2: contains
    for f in dsm_fields:
        if f in mapping: continue
        dn = dsm_norms[f]
        if len(dn) < 5: continue
        for sn, sc in src_map.items():
            if sc in used or len(sn) < 5: continue
            if dn in sn or sn in dn:
                mapping[f] = sc; used.add(sc); break

    # Pass 3: fuzzy 80%
    for f in dsm_fields:
        if f in mapping: continue
        dn = dsm_norms[f]
        best = 0; best_c = None
        for sn, sc in src_map.items():
            if sc in used: continue
            s = SequenceMatcher(None, dn, sn).ratio()
            if s > best: best = s; best_c = sc
        if best >= 0.80 and best_c:
            mapping[f] = best_c; used.add(best_c)

    # Pass 4: word overlap 60%
    for f in dsm_fields:
        if f in mapping: continue
        dw = set(dsm_norms[f].split('_'))
        if len(dw) < 2: continue
        for sn, sc in src_map.items():
            if sc in used: continue
            sw = set(sn.split('_'))
            ov = len(dw & sw)
            if ov / len(dw) >= 0.6 and ov >= 2:
                mapping[f] = sc; used.add(sc); break

    return mapping

def detect_ds(sn, cols):
    s = sn.lower().strip().replace(' ','_')
    for dk in DSM:
        if s == dk.lower() or s.startswith(dk.lower()+'_'): return dk
    tk = {'cba':'CBA','cap':'CAP','bc':'BC','cmc':'CMC','ccg':'CCG','fra':'FRA','pis':'PIS','bs':'BS','ib':'IB','loan':'CBA','credit_borrower':'CBA','application':'CAP','cheque':'BC','bounced':'BC','collateral':'CMC','guarantor':'CCG','fraud':'FRA','malpractice':'FRA','stakeholder':'PIS','branch':'IB','participating':'PI'}
    for t, dk in tk.items():
        if t in s: return dk
    cn = ' '.join(norm(c) for c in cols)
    if 'credit_account_reference' in cn: return 'CBA'
    if 'credit_application_reference' in cn: return 'CAP'
    if 'cheque_number' in cn: return 'BC'
    if 'collateral_type' in cn: return 'CMC'
    if 'guarantor_classification' in cn: return 'CCG'
    if 'incident_date' in cn: return 'FRA'
    return None

def clean_sheet(raw):
    df = raw.copy()
    if df.empty: return df, 0

    # Check if first column is H/D marker
    fc = str(df.columns[0]).strip()
    fc_vals = df[df.columns[0]].astype(str).str.strip().str.upper().unique().tolist()

    if fc.lower() in ['data','record_id','record','type'] or set(fc_vals) <= {'H','D','**','NAN',''}:
        hd_col = df.columns[0]
        # Count D rows before filtering
        d_mask = df[hd_col].astype(str).str.strip().str.upper() == 'D'
        total_d = d_mask.sum()
        df = df[d_mask].drop(columns=[hd_col]).reset_index(drop=True)
        return df, total_d

    return df, len(df)

def main():
    st.set_page_config(page_title='DATAMAP',layout='wide')
    st.title('DATAMAP - BOU DSM v8.0 / DVR v6.0')
    st.caption('Smart column matching with data populated in output')

    st.sidebar.header('Settings')
    pi_code = st.sidebar.text_input('PI Code','CB999')
    pi_name = st.sidebar.text_input('Institution Name','SAMPLE INSTITUTION LTD')
    sub_dt = st.sidebar.date_input('Submission Date',value=datetime.date.today().replace(day=28))
    sub = sub_dt.strftime('%Y%m%d')
    cre = datetime.date.today().strftime('%Y%m%d')
    st.sidebar.markdown('---')
    for dk in DSM: st.sidebar.text(dk+': '+str(len(DSM[dk])+1)+' cols')
    st.sidebar.warning('Prototype - verify outputs')

    up = st.file_uploader('Upload Excel or CSV',type=['xlsx','xls','csv'])
    if not up:
        st.info('Upload file to begin')
        return

    if up.name.endswith('.csv'):
        sheets = {'Sheet1': pd.read_csv(up)}
    else:
        xls = pd.ExcelFile(up)
        sheets = {sn: pd.read_excel(xls,sheet_name=sn) for sn in xls.sheet_names}

    st.success(up.name+' | '+str(len(sheets))+' sheet(s): '+', '.join(sheets.keys()))

    # Show raw data first
    for sn, df in sheets.items():
        with st.expander('Raw data: '+sn+' ('+str(len(df))+' rows x '+str(len(df.columns))+' cols)'):
            st.dataframe(df.head(10),use_container_width=True)

    if st.button('Process and Map',type='primary'):
        results = {}
        log = []

        for sn, raw in sheets.items():
            if raw.empty:
                log.append({'Sheet':sn,'Dataset':'','Records':0,'Matched':'','Status':'Empty'})
                continue

            df, row_count = clean_sheet(raw)

            if df.empty:
                log.append({'Sheet':sn,'Dataset':'','Records':0,'Matched':'','Status':'No data rows'})
                continue

            dk = detect_ds(sn, df.columns.tolist())
            if dk is None:
                log.append({'Sheet':sn,'Dataset':'?','Records':len(df),'Matched':'','Status':'Cannot detect'})
                continue

            dsm_fields = DSM[dk]
            col_map = smart_match(df.columns.tolist(), dsm_fields)

            # BUILD OUTPUT WITH DATA
            out_rows = []
            for idx in range(len(df)):
                row = df.iloc[idx]
                r = ['D']
                for f in dsm_fields:
                    if f in col_map:
                        src_col = col_map[f]
                        if src_col in df.columns:
                            r.append(ss(row[src_col]))
                        else:
                            r.append('')
                    else:
                        r.append('')
                out_rows.append(r)

            out_cols = ['Record_ID'] + dsm_fields
            results[dk] = {'sn':sn,'rows':out_rows,'cols':out_cols,'map':col_map,'matched':len(col_map),'total':len(dsm_fields),'src_rows':len(df)}
            log.append({'Sheet':sn,'Dataset':dk,'Records':len(out_rows),'Matched':str(len(col_map))+'/'+str(len(dsm_fields)),'Status':'OK - data mapped'})

        # Samples for missing datasets
        for dk in DSM:
            if dk not in results:
                fields = DSM[dk]
                out_cols = ['Record_ID'] + fields
                rows = [['D',pi_code]+['']*(len(fields)-1) for _ in range(3)]
                results[dk] = {'sn':'(samples)','rows':rows,'cols':out_cols,'map':{},'matched':0,'total':len(fields),'src_rows':0}
                log.append({'Sheet':'','Dataset':dk,'Records':3,'Matched':'0','Status':'Blank samples'})

        st.session_state['r'] = results
        st.session_state['log'] = log

    if 'r' not in st.session_state: return
    results = st.session_state['r']
    log = st.session_state['log']

    st.header('Summary')
    st.dataframe(pd.DataFrame(log),use_container_width=True)

    st.header('Mapping Details')
    for dk in DSM:
        if dk not in results: continue
        r = results[dk]
        if not r['map']: continue
        with st.expander(dk+' | '+str(r['matched'])+'/'+str(r['total'])+' matched | '+str(len(r['rows']))+' records'):
            md = []
            for d, s in r['map'].items():
                md.append({'DSM Field':d,'Source Column':s,'Data':'YES'})
            for f in DSM[dk]:
                if f not in r['map']:
                    md.append({'DSM Field':f,'Source Column':'','Data':'BLANK'})
            st.dataframe(pd.DataFrame(md),use_container_width=True,height=min(500,len(md)*35+50))

    st.header('Output Data Preview')
    for dk in DSM:
        if dk not in results: continue
        r = results[dk]
        with st.expander(dk+' - '+LABELS.get(dk,dk)+' | '+str(len(r['rows']))+' rows x '+str(len(r['cols']))+' cols'):
            pdf = pd.DataFrame(r['rows'][:20],columns=r['cols'])
            st.dataframe(pdf,use_container_width=True)
            # Count non-empty cells
            data_cells = sum(1 for row in r['rows'][:20] for v in row if v and v != 'D')
            st.text('Data cells in preview: '+str(data_cells))

    st.header('Export')
    fn = pi_code + sub

    # Combined Excel with all data
    buf = io.BytesIO()
    with pd.ExcelWriter(buf,engine='openpyxl') as w:
        for dk in DSM:
            if dk not in results: continue
            r = results[dk]
            pd.DataFrame(r['rows'],columns=r['cols']).to_excel(w,sheet_name=dk,index=False)
    st.download_button('ALL ('+fn+'_ALL.xlsx)',buf.getvalue(),fn+'_ALL.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    st.markdown('**CSV files (pipe-delimited with H header):**')
    cc = st.columns(5)
    for i, dk in enumerate(DSM):
        if dk not in results: continue
        r = results[dk]
        hdr = '|'.join(q(x) for x in ['H',pi_code,pi_name,sub,DSM_VERSION,cre,dk])
        lines = [hdr]
        for row in r['rows']:
            lines.append('|'.join(q(v) for v in row))
        csv = '\n'.join(lines)
        with cc[i%5]:
            st.download_button(dk+'.csv',csv,fn+dk+'.csv','text/csv',key='c'+dk)

    st.markdown('**Excel files:**')
    xc = st.columns(5)
    for i, dk in enumerate(DSM):
        if dk not in results: continue
        r = results[dk]
        b = io.BytesIO()
        with pd.ExcelWriter(b,engine='openpyxl') as w:
            pd.DataFrame(r['rows'],columns=r['cols']).to_excel(w,sheet_name=dk,index=False)
        with xc[i%5]:
            st.download_button(dk+'.xlsx',b.getvalue(),fn+dk+'.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',key='x'+dk)

if __name__=='__main__': main()
