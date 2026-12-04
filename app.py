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

# Expand abbreviations and common variants before matching
EXPAND = {
    "pay't":"payment","payt":"payment","amt":"amount","no":"number","nr":"number",
    "num":"number","ref":"reference","freq":"frequency","id":"identification",
    "info":"information","addr":"address","tel":"telephone","mob":"mobile",
    "fax":"facsimile","desc":"description","cert":"certificate","reg":"registration",
    "cls":"classification","class":"classification","stat":"status","dt":"date",
    "bal":"balance","int":"interest","calc":"calculation","meth":"method",
    "disb":"disbursement","arrrs":"arrears","restruc":"restructured",
    "instl":"instalment","instal":"instalment","inst":"instalment",
    "prov":"provision","clos":"closure","reas":"reason",
    "own":"ownership","oship":"ownership",
    "dial":"dialling","code":"code","ctry":"country",
    "borr":"borrower","guar":"guarantor","stkhldr":"stakeholder",
    "shrhld":"shareholder","coll":"collateral","val":"valuation",
    "mkt":"market","frc":"forced","exp":"expiry",
    "employ":"employment","occ":"occupation","emp":"employer",
    "sal":"salary","inc":"income",
}

def ss(v):
    if v is None: return ''
    if isinstance(v, float) and np.isnan(v): return ''
    return str(v).strip()

def q(v): return '"'+ss(v)+'"'

def expand_text(t):
    t = re.sub(r"[^a-z0-9\s]", " ", t.lower())
    words = t.split()
    out = []
    for w in words:
        out.append(EXPAND.get(w, w))
    return ' '.join(out)

def norm(c):
    t = expand_text(str(c))
    return re.sub(r'\s+','_',t).strip('_')

def similarity(a, b):
    return SequenceMatcher(None, a, b).ratio()

def smart_match(src_cols, dsm_fields):
    mapping = {}
    used_src = set()

    # Build normalized lookups
    src_map = {}
    for c in src_cols:
        n = norm(c)
        if n not in src_map:
            src_map[n] = c

    dsm_map = {}
    for f in dsm_fields:
        n = norm(f)
        dsm_map[f] = n

    # Pass 1: Exact normalized match
    for dsm_f in dsm_fields:
        dn = dsm_map[dsm_f]
        if dn in src_map and src_map[dn] not in used_src:
            mapping[dsm_f] = src_map[dn]
            used_src.add(src_map[dn])

    # Pass 2: One contains the other (long enough to avoid false matches)
    for dsm_f in dsm_fields:
        if dsm_f in mapping: continue
        dn = dsm_map[dsm_f]
        if len(dn) < 5: continue
        for sn, sc in src_map.items():
            if sc in used_src: continue
            if len(sn) < 5: continue
            if dn in sn or sn in dn:
                mapping[dsm_f] = sc
                used_src.add(sc)
                break

    # Pass 3: Fuzzy match (similarity > 0.80)
    for dsm_f in dsm_fields:
        if dsm_f in mapping: continue
        dn = dsm_map[dsm_f]
        best_score = 0
        best_src = None
        for sn, sc in src_map.items():
            if sc in used_src: continue
            score = similarity(dn, sn)
            if score > best_score:
                best_score = score
                best_src = sc
        if best_score >= 0.80 and best_src:
            mapping[dsm_f] = best_src
            used_src.add(best_src)

    # Pass 4: Key word overlap (at least 60% of DSM words found in source)
    for dsm_f in dsm_fields:
        if dsm_f in mapping: continue
        dn = dsm_map[dsm_f]
        dw = set(dn.split('_'))
        if len(dw) < 2: continue
        for sn, sc in src_map.items():
            if sc in used_src: continue
            sw = set(sn.split('_'))
            overlap = len(dw & sw)
            if overlap / len(dw) >= 0.6 and overlap >= 2:
                mapping[dsm_f] = sc
                used_src.add(sc)
                break

    # Pass 5: Position-based for remaining (same column index if source has same count)
    # Skip this - too risky

    return mapping

def detect_ds(sn, cols):
    s = sn.lower().strip().replace(' ','_')
    for dk in DSM:
        if s == dk.lower() or s.startswith(dk.lower()+'_'): return dk
    tk = {'cba':'CBA','cap':'CAP','bc':'BC','cmc':'CMC','ccg':'CCG','fra':'FRA','pis':'PIS','bs':'BS','ib':'IB',
          'loan':'CBA','credit_borrower':'CBA','borrower_account':'CBA',
          'application':'CAP','credit_app':'CAP',
          'cheque':'BC','bounced':'BC',
          'collateral':'CMC','material':'CMC',
          'guarantor':'CCG','credit_guarantor':'CCG',
          'fraud':'FRA','malpractice':'FRA',
          'stakeholder':'PIS','institution_stak':'PIS',
          'borrower_stak':'BS',
          'branch':'IB','institution_branch':'IB',
          'participating':'PI'}
    for t, dk in tk.items():
        if t in s: return dk
    cn = ' '.join(norm(c) for c in cols)
    if 'credit_account_reference' in cn or 'credit_account_date' in cn: return 'CBA'
    if 'credit_application_reference' in cn: return 'CAP'
    if 'cheque_number' in cn: return 'BC'
    if 'collateral_type' in cn: return 'CMC'
    if 'guarantor_classification' in cn: return 'CCG'
    if 'incident_date' in cn: return 'FRA'
    return None

def main():
    st.set_page_config(page_title='DATAMAP',layout='wide')
    st.title('DATAMAP - BOU DSM v8.0 / DVR v6.0')

    st.sidebar.header('Settings')
    pi_code = st.sidebar.text_input('PI Code','CB999')
    pi_name = st.sidebar.text_input('Institution Name','SAMPLE INSTITUTION LTD')
    sub_dt = st.sidebar.date_input('Submission Date',value=datetime.date.today().replace(day=28))
    sub = sub_dt.strftime('%Y%m%d')
    cre = datetime.date.today().strftime('%Y%m%d')
    st.sidebar.markdown('---')
    for dk in DSM:
        st.sidebar.text(dk+': '+str(len(DSM[dk])+1)+' cols')
    st.sidebar.warning('Prototype - verify outputs')

    up = st.file_uploader('Upload Excel or CSV',type=['xlsx','xls','csv'])
    if not up:
        st.info('Upload a file. Multi-sheet Excel supported. Each sheet auto-detected as a dataset.')
        return

    if up.name.endswith('.csv'):
        sheets = {'Sheet1': pd.read_csv(up)}
    else:
        xls = pd.ExcelFile(up)
        sheets = {sn: pd.read_excel(xls,sheet_name=sn) for sn in xls.sheet_names}

    st.success(up.name+' | '+str(len(sheets))+' sheet(s): '+', '.join(sheets.keys()))

    if st.button('Process',type='primary'):
        results = {}
        log = []

        for sn, raw in sheets.items():
            if raw.empty:
                log.append({'Sheet':sn,'Dataset':'','Status':'Empty - skipped','Matched':'','Records':0})
                continue
            df = raw.copy()

            # Remove H/D record column
            fc = str(df.columns[0]).strip().lower()
            if fc in ['data','record_id','h','d','record','type']:
                hd = df.columns[0]
                df = df[df[hd].astype(str).str.strip().str.upper()=='D'].drop(columns=[hd]).reset_index(drop=True)
                if df.empty:
                    log.append({'Sheet':sn,'Dataset':'','Status':'No D rows','Matched':'','Records':0})
                    continue

            dk = detect_ds(sn, df.columns.tolist())
            if dk is None:
                log.append({'Sheet':sn,'Dataset':'?','Status':'Cannot detect dataset','Matched':'','Records':len(df)})
                continue

            dsm_fields = DSM[dk]
            col_map = smart_match(df.columns.tolist(), dsm_fields)
            matched = len(col_map)
            total = len(dsm_fields)

            # Build output: DSM columns in order, data from source where matched
            out_rows = []
            for _, row in df.iterrows():
                r = ['D']
                for f in dsm_fields:
                    if f in col_map and col_map[f] in row.index:
                        r.append(ss(row[col_map[f]]))
                    else:
                        r.append('')
                out_rows.append(r)

            out_cols = ['Record_ID'] + dsm_fields
            results[dk] = {'sn':sn,'rows':out_rows,'cols':out_cols,'map':col_map,'matched':matched,'total':total}
            log.append({'Sheet':sn,'Dataset':dk,'Status':'Mapped','Matched':str(matched)+'/'+str(total),'Records':len(out_rows)})

        # Samples for missing
        for dk in DSM:
            if dk not in results:
                dsm_fields = DSM[dk]
                out_cols = ['Record_ID'] + dsm_fields
                rows = []
                for n in range(1,4):
                    r = ['D'] + ['']*len(dsm_fields)
                    r[1] = pi_code
                    rows.append(r)
                results[dk] = {'sn':'(samples)','rows':rows,'cols':out_cols,'map':{},'matched':0,'total':len(dsm_fields)}
                log.append({'Sheet':'','Dataset':dk,'Status':'3 blank samples','Matched':'0/'+str(len(dsm_fields)),'Records':3})

        st.session_state['r'] = results
        st.session_state['log'] = log

    if 'r' not in st.session_state: return
    results = st.session_state['r']
    log = st.session_state['log']

    st.header('Processing Summary')
    st.dataframe(pd.DataFrame(log),use_container_width=True)

    st.header('Column Mapping')
    for dk in DSM:
        if dk not in results: continue
        r = results[dk]
        if not r['map']: continue
        with st.expander(dk+' - '+LABELS.get(dk,dk)+' | '+str(r['matched'])+'/'+str(r['total'])+' matched | '+str(len(r['rows']))+' records'):
            md = [{'DSM Column (output)':d,'Source Column (input)':s,'Match':'Y'} for d,s in r['map'].items()]
            unm = [f for f in DSM[dk] if f not in r['map']]
            for u in unm:
                md.append({'DSM Column (output)':u,'Source Column (input)':'','Match':'BLANK'})
            st.dataframe(pd.DataFrame(md),use_container_width=True,height=min(600,len(md)*35+50))

    st.header('Output Preview')
    for dk in DSM:
        if dk not in results: continue
        r = results[dk]
        with st.expander(dk+' | '+str(len(r['rows']))+' rows x '+str(len(r['cols']))+' cols'):
            st.dataframe(pd.DataFrame(r['rows'][:15],columns=r['cols']),use_container_width=True)

    st.header('Export')
    fn = pi_code + sub

    # Combined Excel
    buf = io.BytesIO()
    with pd.ExcelWriter(buf,engine='openpyxl') as w:
        for dk in DSM:
            if dk not in results: continue
            r = results[dk]
            pd.DataFrame(r['rows'],columns=r['cols']).to_excel(w,sheet_name=dk,index=False)
    st.download_button('ALL DATASETS ('+fn+'_ALL.xlsx)',buf.getvalue(),fn+'_ALL.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')

    st.markdown('**Individual CSV files** (pipe-delimited, with H header):')
    cc = st.columns(5)
    for i,dk in enumerate(DSM):
        if dk not in results: continue
        r = results[dk]
        hdr = '|'.join(q(x) for x in ['H',pi_code,pi_name,sub,DSM_VERSION,cre,dk])
        lines = [hdr]
        for row in r['rows']:
            lines.append('|'.join(q(v) for v in row))
        csv = '\n'.join(lines)
        with cc[i%5]:
            st.download_button(dk+'.csv',csv,fn+dk+'.csv','text/csv',key='c'+dk)

    st.markdown('**Individual Excel files:**')
    xc = st.columns(5)
    for i,dk in enumerate(DSM):
        if dk not in results: continue
        r = results[dk]
        b = io.BytesIO()
        with pd.ExcelWriter(b,engine='openpyxl') as w:
            pd.DataFrame(r['rows'],columns=r['cols']).to_excel(w,sheet_name=dk,index=False)
        with xc[i%5]:
            st.download_button(dk+'.xlsx',b.getvalue(),fn+dk+'.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',key='x'+dk)

if __name__=='__main__': main()
