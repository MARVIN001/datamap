import streamlit as st
import pandas as pd
import numpy as np
import re, io, datetime

DSM_VERSION = '8.0'
II_FIELDS = ['II_Registration_Certificate_Number','II_Tax_Identification_Number','II_FCS_Number','II_Passport_Number','II_Drivers_Licence_ID_Number','II_Drivers_License_Permit_Number','II_Country_ID','II_Country_Issuing_Authority','II_Nationality','II_Country_Of_Issue','II_Refugee_Number','II_Work_Permit_Number']
GSCAFB_FIELDS = ['GSCAFB_Business_Name','GSCAFB_Trading_Name','GSCAFB_Activity_Description','GSCAFB_Industry_Sector_Code','GSCAFB_Date_Registered','GSCAFB_Business_Type_Code','GSCAFB_Surname','GSCAFB_Forename1','GSCAFB_Forename2','GSCAFB_Forename3','GSCAFB_Gender','GSCAFB_Marital_Status','GSCAFB_Date_of_Birth']
EI_FIELDS = ['EI_Employment_Type','EI_Primary_Occupation','EI_Employer_Name','EI_Employee_Number','EI_Employment_Date','EI_Income_Band','EI_Salary_Frequency']
PCI_FIELDS = ['PCI_Unit_Number','PCI_Building_Name','PCI_Floor_Number','PCI_Plot_or_Street_Number','PCI_LC_or_Street_Name','PCI_Parish','PCI_Suburb','PCI_Village','PCI_County_or_Town','PCI_District','PCI_Region','PCI_PO_Box_Number','PCI_Post_Office_Town','PCI_Country_Code','PCI_Period_At_Address','PCI_Flag_of_Ownership','PCI_Primary_Number_Country_Dialling_Code','PCI_Primary_Number_Telephone_Number','PCI_Other_Number_Country_Dialling_Code','PCI_Other_Number_Telephone_Number','PCI_Mobile_Number_Country_Dialling_Code','PCI_Mobile_Number_Telephone_Number','PCI_Facsimile_Country_Dialling_Code','PCI_Facsimile_Number','PCI_Email_Address','PCI_Web_site','PCI_Latitude','PCI_Longitude']
SCI_FIELDS = ['SCI_Unit_Number','SCI_Unit_Name','SCI_Floor_Number','SCI_Plot_or_Street_Number','SCI_LC_or_Street_Name','SCI_Parish','SCI_Suburb','SCI_Village','SCI_County_or_Town','SCI_District','SCI_Region','SCI_PO_Box_Number','SCI_Post_Office_Town','SCI_Country_Code','SCI_Period_At_Address','SCI_Flag_for_Ownership','SCI_Primary_Number_Country_Dialling_Code','SCI_Primary_Number_Telephone_Number','SCI_Other_Number_Country_Dialling_Code','SCI_Other_Number_Telephone_Number','SCI_Mobile_Number_Country_Dialling_Code','SCI_Mobile_Number_Telephone_Number','SCI_Facsimile_Country_Dialling_Code','SCI_Facsimile_Number','SCI_Email_Address','SCI_Web_site','SCI_Latitude','SCI_Longitude']
PI_FIELDS = ['Record_ID','PI_Identification_Code','Institution_Type','Institution_Name','License_Issuing_Date','License_Number'] + PCI_FIELDS
IB_FIELDS = ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Branch_Name','Branch_Type','Date_Opened'] + PCI_FIELDS
CBA_FIELDS = ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Borrowers_Client_Number','Borrower_Classification','Credit_Account_Reference','Credit_Account_Date','Credit_Amount','Credit_Amount_UGX_Equivalent','Facility_Amount_Granted','Credit_Amount_Drawdown','Credit_Amount_Drawdown_UGX_Equivalent','Credit_Account_Type','Group_Identification_Joint_Account_Identification','Transaction_Date','Currency','Opening_Balance_Indicator','Maturity_Date','Type_of_Interest','Interest_Calculation_Method','Annual_Interest_Rate_at_Disbursement','Annual_Interest_Rate_at_Reporting','Date_of_First_Payment','Credit_Amortization_Type','Credit_Payment_Frequency','Number_of_Payments','Monthly_Instalment_Amount','Current_Balance_Amount','Current_Balance_Amount_UGX_Equivalent','Current_Balance_Indicator','Last_Payment_Date','Last_Payment_Amount','Credit_Account_Status','Last_Status_Change_Date','Credit_Account_Risk_Classification','Credit_Account_Arrears_Date','Number_of_Days_in_Arrears','Balance_Overdue','Flag_for_Restructured_Credit','Old_Branch_Code','Old_Account_Number','Old_Client_Number','Old_PI_Identification_Code','Credit_Account_Closure_Date','Credit_Account_Closure_Reason','Specific_Provision_Amount','Client_Consent_Flag','Client_Advice_Notice_Flag','Term','Loan_Purpose','Group_Joint_Account_Exposure_Amount','Flag_for_Group','Flag_for_Joint_Account','Mode_of_Restructure','Risk_Classification_Criteria'] + II_FIELDS + GSCAFB_FIELDS + EI_FIELDS + PCI_FIELDS + SCI_FIELDS
CAP_FIELDS = ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Client_Number','Credit_Application_Reference','Applicant_Classification','Credit_Application_Date','Amount','Currency','Credit_Account_or_Loan_Product_Type','Credit_Application_Status','Last_Status_Change_Date','Credit_Application_Duration','Rejection_Reason','Client_Consent_flag','Group_Identification_Joint_Account_Identification','Credit_Amount_Approved','Currency_Approved'] + II_FIELDS + GSCAFB_FIELDS + EI_FIELDS + PCI_FIELDS + SCI_FIELDS
BC_FIELDS = ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Client_Number','PI_Client_Classification','Cheque_Account_Reference_Number','Cheque_Account_Opened_Date','Cheque_Account_Classification','Cheque_Account_Type','Cheque_Number','Cheque_Amount','Cheque_Currency','Cheque_Bounce_Date','Cheque_Account_Bounce_Reason'] + II_FIELDS + GSCAFB_FIELDS + EI_FIELDS + PCI_FIELDS + SCI_FIELDS
PIS_FIELDS = ['Record_ID','PI_Identification_Code','Stakeholder_Type','Stakeholder_Category','Shareholder_Percentage'] + II_FIELDS + GSCAFB_FIELDS + EI_FIELDS + PCI_FIELDS + SCI_FIELDS
BS_FIELDS = ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Borrowers_Client_Number','Stakeholder_Type','Stakeholder_Category','Shareholder_Percentage'] + II_FIELDS + GSCAFB_FIELDS + EI_FIELDS + PCI_FIELDS + SCI_FIELDS
CMC_FIELDS = ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Borrowers_Client_Number','Borrower_Account_Reference','Borrower_Classification','Collateral_Type_Identification','Collateral_Reference_Number','Collateral_Description','Collateral_Currency','Collateral_Open_Market_Value','Collateral_Forced_Sale_Value','Collateral_Valuation_Expiry_Date','Instrument_of_Claim','Valuation_Date']
CCG_FIELDS = ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Borrowers_Client_Number','Borrower_Account_Reference','Guarantor_Classification','Guarantee_Type','Guarantor_Type','Group_Identification_Joint_Account_Identification'] + II_FIELDS + GSCAFB_FIELDS + EI_FIELDS + PCI_FIELDS + SCI_FIELDS
FRA_FIELDS = ['Record_ID','PI_Identification_Code','Branch_Identification_Code','Client_Number','Consumer_Classification','Category_Code','Sub_Category_Code','Incident_Date','Loss_Amount','Currency_Type','Incident_Details','Forensic_Information_Available'] + II_FIELDS + GSCAFB_FIELDS + EI_FIELDS + PCI_FIELDS + SCI_FIELDS
DATASET_REGISTRY = {'PI':{'fields':PI_FIELDS,'id':'PI','label':'Participating Institution'},'IB':{'fields':IB_FIELDS,'id':'IB','label':'Institution Branch'},'CBA':{'fields':CBA_FIELDS,'id':'CBA','label':'Credit Borrower Account'},'CAP':{'fields':CAP_FIELDS,'id':'CAP','label':'Credit Application'},'BC':{'fields':BC_FIELDS,'id':'BC','label':'Bounced Cheques'},'PIS':{'fields':PIS_FIELDS,'id':'PIS','label':'PI Stakeholder'},'BS':{'fields':BS_FIELDS,'id':'BS','label':'Borrower Stakeholder'},'CMC':{'fields':CMC_FIELDS,'id':'CMC','label':'Collateral - Material'},'CCG':{'fields':CCG_FIELDS,'id':'CCG','label':'Collateral - Guarantor'},'FRA':{'fields':FRA_FIELDS,'id':'FRA','label':'Financial Malpractice'}}

def map_cba(row,pi,ccy,lp,sub,cm):
    s=lambda k:_s(row,cm,k); dp=safe_str(s('DaysPast')) or '0'; status=translate(s('Status'),STATUS_MAP,'5'); risk=classify_risk(dp); prod=translate(s('Loan Product'),PRODUCT_MAP,'10')
    nm=safe_str(s('Name2')) or safe_str(s('Name1')); sn,f1,f2,f3=parse_name(nm); emp=parse_employer(s('Name1')); ann=parse_interest_rate(s('Interest Rate'))
    td=parse_duration_days(s('Duration')); tm=parse_duration_months(s('Duration')); freq=translate(s('Repayment'),FREQUENCY_MAP,'5')
    ddt=fmt_date(s('Disbursed Date')); ldt=fmt_date(s('Last Pay_t Date')); txn=ldt or ddt; cdt,crs='',''
    if status in ('3','4'): cdt=ldt or ddt; crs='3' if status=='3' else '2'
    bal=safe_str(s('Outstanding')) or safe_str(s('Balance')) or '0'
    try: bn=float(bal.replace(',',''))
    except: bn=0
    bi='1' if status=='4' and bn==0 else '0'; adt=''
    try:
        dpv=int(float(dp))
        if dpv>0 and sub: sd=datetime.datetime.strptime(sub,'%Y%m%d'); adt=(sd-datetime.timedelta(days=dpv)).strftime('%Y%m%d')
    except: pass
    core=['D',pi,safe_str(s('Branch')),safe_str(s('Borrower#')),'0',safe_str(s('Loan#')),ddt,fmt_amount(s('Disbursed')),'','','','',prod,'',txn,ccy,'1',fmt_date(s('Maturity')),'0','1',ann,ann,'',safe_str(s('Amortization')) or '0',freq,str(tm) if tm else '','',fmt_amount(s('Outstanding') or s('Balance')),'',bi,ldt,fmt_amount(s('Last Pay_t Amount')),status,ddt,risk,adt,safe_str(dp),fmt_amount(s('PendingDue')),'1','','','','',cdt,crs,'','Y','Y',str(td) if td else '',lp,'','1','1','','0']
    out=core+_ii(safe_str(s('ID NUMBER')))+_gs(sn,f1,f2,f3)+_ei(emp)+_pci()+_sci()
    t=len(CBA_FIELDS)
    while len(out)<t: out.append('')
    return out[:t]
def map_cap(row,pi,ccy,sub,cm):
    s=lambda k:_s(row,cm,k); nm=safe_str(s('Name2')) or safe_str(s('Name1')); sn,f1,f2,f3=parse_name(nm)
    prod=translate(s('Product'),PRODUCT_MAP,'10'); stat=translate(s('App Status'),{'approved':'0','cancelled':'1','pending':'2','rejected':'6'},'2'); adt=fmt_date(s('App Date'))
    core=['D',pi,safe_str(s('Branch')),safe_str(s('Client#')),safe_str(s('Application Ref')),'0',adt,fmt_amount(s('Amount')),ccy,prod,stat,adt,safe_str(s('Duration')),safe_str(s('Rejection')),'Y','',fmt_amount(s('Approved Amount') or s('Amount')),safe_str(s('Approved Currency')) or ccy]
    out=core+_ii(safe_str(s('ID NUMBER')))+_gs(sn,f1,f2,f3)+_ei('')+_pci()+_sci()
    t=len(CAP_FIELDS)
    while len(out)<t: out.append('')
    return out[:t]
def map_bc(row,pi,ccy,cm):
    s=lambda k:_s(row,cm,k); nm=safe_str(s('Name2')) or safe_str(s('Name1')); sn,f1,f2,f3=parse_name(nm)
    core=['D',pi,safe_str(s('Branch')),safe_str(s('Client#')),'0',safe_str(s('Cheque Account Ref')),fmt_date(s('Account Opened')),'0','0',safe_str(s('Cheque Number')),fmt_amount(s('Cheque Amount')),safe_str(s('Currency')) or ccy,fmt_date(s('Bounce Date')),safe_str(s('Bounce Reason'))]
    out=core+_ii(safe_str(s('ID NUMBER')))+_gs(sn,f1,f2,f3)+_ei('')+_pci()+_sci()
    t=len(BC_FIELDS)
    while len(out)<t: out.append('')
    return out[:t]
def map_pis(row,pi,cm):
    s=lambda k:_s(row,cm,k); nm=safe_str(s('Name2')) or safe_str(s('Name1')); sn,f1,f2,f3=parse_name(nm)
    core=['D',pi,'0',translate(s('Stakeholder Category'),STAKEHOLDER_CAT_MAP,'0'),fmt_amount(s('Shareholder %'))]
    out=core+_ii(safe_str(s('ID NUMBER')))+_gs(sn,f1,f2,f3)+_ei('')+_pci()+_sci()
    t=len(PIS_FIELDS)
    while len(out)<t: out.append('')
    return out[:t]
def map_bs(row,pi,cm):
    s=lambda k:_s(row,cm,k); nm=safe_str(s('Name2')) or safe_str(s('Name1')); sn,f1,f2,f3=parse_name(nm)
    core=['D',pi,safe_str(s('Branch')),safe_str(s('Borrower#')),'0',translate(s('Stakeholder Category'),STAKEHOLDER_CAT_MAP,'0'),fmt_amount(s('Shareholder %'))]
    out=core+_ii(safe_str(s('ID NUMBER')))+_gs(sn,f1,f2,f3)+_ei('')+_pci()+_sci()
    t=len(BS_FIELDS)
    while len(out)<t: out.append('')
    return out[:t]
def map_cmc(row,pi,ccy,cm):
    s=lambda k:_s(row,cm,k)
    out=['D',pi,safe_str(s('Branch')),safe_str(s('Borrower#')),safe_str(s('Account Ref')),'0',translate(s('Collateral Type'),COLLATERAL_MAP,'9'),safe_str(s('Collateral Ref')),safe_str(s('Description')),safe_str(s('Currency')) or ccy,fmt_amount(s('Market Value')),fmt_amount(s('Forced Sale')),fmt_date(s('Valuation Expiry')),safe_str(s('Instrument')),fmt_date(s('Valuation Date'))]
    t=len(CMC_FIELDS)
    while len(out)<t: out.append('')
    return out[:t]
def map_ccg(row,pi,cm):
    s=lambda k:_s(row,cm,k); nm=safe_str(s('Name2')) or safe_str(s('Name1')); sn,f1,f2,f3=parse_name(nm)
    core=['D',pi,safe_str(s('Branch')),safe_str(s('Borrower#')),safe_str(s('Account Ref')),'0','0','0',safe_str(s('Group ID'))]
    out=core+_ii(safe_str(s('ID NUMBER')))+_gs(sn,f1,f2,f3)+_ei('')+_pci()+_sci()
    t=len(CCG_FIELDS)
    while len(out)<t: out.append('')
    return out[:t]
def map_fra(row,pi,ccy,cm):
    s=lambda k:_s(row,cm,k); nm=safe_str(s('Name2')) or safe_str(s('Name1')); sn,f1,f2,f3=parse_name(nm)
    core=['D',pi,safe_str(s('Branch')),safe_str(s('Client#')),'0',translate(s('Category'),FRAUD_CAT_MAP,'4'),safe_str(s('Sub Category')),fmt_date(s('Incident Date')),fmt_amount(s('Loss Amount')),safe_str(s('Currency')) or ccy,safe_str(s('Incident Details')),'N']
    out=core+_ii(safe_str(s('ID NUMBER')))+_gs(sn,f1,f2,f3)+_ei('')+_pci()+_sci()
    t=len(FRA_FIELDS)
    while len(out)<t: out.append('')
    return out[:t]
def map_pi(row,pi,cm):
    s=lambda k:_s(row,cm,k)
    out=['D',pi,'CB',safe_str(s('Institution Name')),fmt_date(s('License Date')),safe_str(s('License Number'))]+_pci()
    t=len(PI_FIELDS)
    while len(out)<t: out.append('')
    return out[:t]
def map_ib(row,pi,cm):
    s=lambda k:_s(row,cm,k)
    out=['D',pi,safe_str(s('Branch Code')),safe_str(s('Branch Name')),'B',fmt_date(s('Date Opened'))]+_pci()
    t=len(IB_FIELDS)
    while len(out)<t: out.append('')
    return out[:t]
MAPPER={'CBA':lambda r,c:map_cba(r,c['pi'],c['ccy'],c['lp'],c['sub'],c['cm']),'CAP':lambda r,c:map_cap(r,c['pi'],c['ccy'],c['sub'],c['cm']),'BC':lambda r,c:map_bc(r,c['pi'],c['ccy'],c['cm']),'PIS':lambda r,c:map_pis(r,c['pi'],c['cm']),'BS':lambda r,c:map_bs(r,c['pi'],c['cm']),'CMC':lambda r,c:map_cmc(r,c['pi'],c['ccy'],c['cm']),'CCG':lambda r,c:map_ccg(r,c['pi'],c['cm']),'FRA':lambda r,c:map_fra(r,c['pi'],c['ccy'],c['cm']),'PI':lambda r,c:map_pi(r,c['pi'],c['cm']),'IB':lambda r,c:map_ib(r,c['pi'],c['cm'])}

GEN_M={1:'PI_Identification_Code'}
DS_M={'CBA':{1:'PI_Identification_Code',5:'Credit_Account_Reference',6:'Credit_Account_Date',15:'Currency',27:'Current_Balance_Amount',32:'Credit_Account_Status'}}
def quality_checks(rows,fields,dk):
    issues=[]; mand=DS_M.get(dk,GEN_M); seen=set()
    for i,row in enumerate(rows,1):
        for idx,nm in mand.items():
            if idx<len(row) and not safe_str(row[idx]): issues.append((i,nm,'Mandatory field empty'))
    return issues
def hdr_line(pi,nm,sd,cd,did): return '|'.join(q(p) for p in ['H',pi,nm,sd,DSM_VERSION,cd,did])
def data_line(row): return '|'.join(q(v) for v in row)
def to_csv(hdr,rows): return chr(10).join([hdr]+[data_line(r) for r in rows])
def to_xlsx(hdr,rows,fields,dk):
    n=len(fields); data=[r[:n] for r in rows]; df=pd.DataFrame(data,columns=fields); buf=io.BytesIO()
    with pd.ExcelWriter(buf,engine='openpyxl') as w:
        pd.DataFrame({'Header':[hdr]}).to_excel(w,sheet_name='Header',index=False)
        df.to_excel(w,sheet_name=dk,index=False)
    return buf.getvalue()
def gen_sample(dk,pi,ccy,n):
    fields=DATASET_REGISTRY[dk]['fields']; t=len(fields); today=datetime.date.today().strftime('%Y%m%d'); mat=(datetime.date.today()+datetime.timedelta(days=365)).strftime('%Y%m%d')
    if dk=='CBA':
        core=['D',pi,'00'+str(n),'CLT'+str(n).zfill(4),'0','LN'+str(n).zfill(6),today,str(n*1000000)+'.00','','','','','10','',today,ccy,'1',mat,'0','1','33.60','33.60','','0','5',str(n),'',str(n*800000)+'.00','','0','','','5',today,'5','','0','0.00','1','','','','','','','','Y','Y','365','1207','','1','1','','0']
        out=core+_ii('CM0000'+str(n)+'00X00A')+_gs('Surname'+str(n),'First'+str(n),'','')+_ei('Employer')+_pci()+_sci()
    elif dk=='CAP':
        core=['D',pi,'00'+str(n),'CLT'+str(n).zfill(4),'APP'+str(n).zfill(6),'0',today,str(n*500000)+'.00',ccy,'10','0',today,'30','','Y','',str(n*500000)+'.00',ccy]
        out=core+_ii('CM0000'+str(n)+'00X00A')+_gs('Surname'+str(n),'First'+str(n),'','')+_ei('')+_pci()+_sci()
    elif dk=='BC':
        core=['D',pi,'00'+str(n),'CLT'+str(n).zfill(4),'0','CHQ'+str(n).zfill(4),today,'0','0',str(n*1000),str(n*50000)+'.00',ccy,today,'63']
        out=core+_ii('CM0000'+str(n)+'00X00A')+_gs('Surname'+str(n),'First'+str(n),'','')+_ei('')+_pci()+_sci()
    elif dk=='PIS':
        core=['D',pi,'0','0',str(n*5)+'.00']
        out=core+_ii('')+_gs('Dir'+str(n),'First'+str(n),'','')+_ei('')+_pci()+_sci()
    elif dk=='BS':
        core=['D',pi,'00'+str(n),'CLT'+str(n).zfill(4),'0','0',str(n*10)+'.00']
        out=core+_ii('')+_gs('Stk'+str(n),'First'+str(n),'','')+_ei('')+_pci()+_sci()
    elif dk=='CMC':
        out=['D',pi,'00'+str(n),'CLT'+str(n).zfill(4),'ACC'+str(n).zfill(4),'0','9','COL'+str(n).zfill(4),'Sample',ccy,str(n*10000000)+'.00',str(n*7000000)+'.00',mat,'6',today]
    elif dk=='CCG':
        core=['D',pi,'00'+str(n),'CLT'+str(n).zfill(4),'ACC'+str(n).zfill(4),'0','0','0','']
        out=core+_ii('CM0000'+str(n)+'00X00A')+_gs('Gtor'+str(n),'First'+str(n),'','')+_ei('')+_pci()+_sci()
    elif dk=='FRA':
        core=['D',pi,'00'+str(n),'CLT'+str(n).zfill(4),'0','1','1',today,str(n*100000)+'.00',ccy,'Sample','N']
        out=core+_ii('CM0000'+str(n)+'00X00A')+_gs('Susp'+str(n),'First'+str(n),'','')+_ei('')+_pci()+_sci()
    elif dk=='PI':
        out=['D',pi,'CB','Sample Bank',today,'LIC00'+str(n)]+_pci()
    elif dk=='IB':
        out=['D',pi,'00'+str(n),'Branch'+str(n),'B',today]+_pci()
    else: out=['D',pi]+['']*(t-2)
    while len(out)<t: out.append('')
    return out[:t]
def get_samples(dk,pi,ccy): return [gen_sample(dk,pi,ccy,i) for i in range(1,4)]
def guess_ds(sn,cols):
    s=sn.lower().strip()
    for dk in DATASET_REGISTRY:
        if s==dk.lower(): return dk
    if 'loan' in s or 'cba' in s: return 'CBA'
    if 'app' in s or 'cap' in s: return 'CAP'
    if 'cheque' in s or 'bc' in s: return 'BC'
    if 'collateral' in s and 'guar' not in s: return 'CMC'
    if 'ccg' in s or 'guar' in s: return 'CCG'
    if 'fra' in s or 'fraud' in s: return 'FRA'
    if 'pis' in s: return 'PIS'
    if 'bs' in s: return 'BS'
    if 'branch' in s or 'ib' in s: return 'IB'
    if 'pi' in s: return 'PI'
    cj=' '.join(c.lower() for c in cols)
    if 'loan#' in cj or 'loan product' in cj: return 'CBA'
    if 'cheque' in cj: return 'BC'
    if 'collateral' in cj: return 'CMC'
    if 'guarantor' in cj: return 'CCG'
    return None
def main():
    st.set_page_config(page_title='DATAMAP',layout='wide')
    st.title('DATAMAP - BOU DSM v8.0 / DVR v6.0')
    st.caption('All 10 CRB datasets - Single or Multi-Sheet')
    st.sidebar.header('Settings')
    pi=st.sidebar.text_input('PI Code','CB999')
    inst=st.sidebar.text_input('Institution','SAMPLE INSTITUTION LTD')
    ccy=st.sidebar.selectbox('Currency',['UGX','USD','EUR','GBP','KES','TZS','RWF'])
    lp=st.sidebar.text_input('Loan Purpose','1207')
    sdt=st.sidebar.date_input('Submission Date',value=datetime.date.today().replace(day=28))
    sub=sdt.strftime('%Y%m%d'); cre=datetime.date.today().strftime('%Y%m%d')
    mode=st.sidebar.radio('Mode',['Single Dataset','Multi-Sheet Workbook'])
    st.sidebar.warning('Prototype only.')
    if mode=='Single Dataset':
        labels={}
        for k,v in DATASET_REGISTRY.items(): labels[k+' - '+v['label']+' ('+str(len(v['fields']))+')']=k
        dk=labels[st.selectbox('Dataset',list(labels.keys()),index=2)]
        info=DATASET_REGISTRY[dk]; fields=info['fields']; did=info['id']
        st.info(info['label']+' - '+str(len(fields))+' columns')
        up=st.file_uploader('Upload',type=['xlsx','xls','csv'],key='s')
        if not up:
            with st.expander('Fields'): st.dataframe(pd.DataFrame({'#':range(len(fields)),'Field':fields}),use_container_width=True,height=400)
            return
        try: df=pd.read_csv(up) if up.name.endswith('.csv') else pd.read_excel(up)
        except Exception as e: st.error(str(e)); return
        st.success(str(len(df))+' rows loaded')
        hints=DATASET_HINTS.get(dk,{}); cm=auto_detect_columns(df.columns.tolist(),hints)
        with st.expander('Mappings',expanded=True):
            all_src=['(skip)']+df.columns.tolist(); adj={}; cols=st.columns(2)
            for i,lg in enumerate(hints.keys()):
                cur=cm.get(lg,''); di=all_src.index(cur) if cur in all_src else 0
                with cols[i%2]:
                    ch=st.selectbox(lg,all_src,index=di,key='s_'+dk+'_'+lg)
                    if ch!='(skip)': adj[lg]=ch
            cm=adj
        st.dataframe(df.head(10),use_container_width=True)
        if st.button('Map',type='primary',key='sr'):
            mapper=MAPPER.get(dk)
            if not mapper: st.error('No mapper'); return
            ctx={'pi':pi,'ccy':ccy,'lp':lp,'sub':sub,'cm':cm}
            mapped=[mapper(row,ctx) for _,row in df.iterrows()]
            st.session_state['m_'+dk]=mapped; st.success(str(len(mapped))+' mapped')
        if 'm_'+dk not in st.session_state: return
        mapped=st.session_state['m_'+dk]
        st.dataframe(pd.DataFrame([r[:len(fields)] for r in mapped[:10]],columns=fields),use_container_width=True)
        h=hdr_line(pi,inst,sub,cre,did); fn=pi+sub+did
        c1,c2=st.columns(2)
        with c1: st.download_button(fn+'.csv',to_csv(h,mapped),fn+'.csv','text/csv')
        with c2: st.download_button(fn+'.xlsx',to_xlsx(h,mapped,fields,dk),fn+'.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    else:
        st.header('Multi-Sheet Workbook')
        st.markdown('Upload Excel with sheets per dataset. Missing datasets get 3 sample records.')
        up=st.file_uploader('Upload workbook',type=['xlsx','xls'],key='m')
        if not up: st.info('Upload .xlsx with sheets: PI,IB,CBA,CAP,BC,PIS,BS,CMC,CCG,FRA'); return
        try: xls=pd.ExcelFile(up); sns=xls.sheet_names
        except Exception as e: st.error(str(e)); return
        st.success(str(len(sns))+' sheets: '+', '.join(sns))
        sm={}; used=set()
        for sn in sns:
            try: dp=pd.read_excel(xls,sheet_name=sn,nrows=3); g=guess_ds(sn,dp.columns.tolist())
            except: g=None
            if g and g not in used: sm[sn]=g; used.add(g)
        opts=['(skip)']+list(DATASET_REGISTRY.keys()); am={}
        c1,c2=st.columns(2)
        for i,sn in enumerate(sns):
            with (c1 if i%2==0 else c2):
                d=sm.get(sn,'(skip)'); di=opts.index(d) if d in opts else 0
                ch=st.selectbox('Sheet: '+sn,opts,index=di,key='sh_'+sn)
                if ch!='(skip)': am[sn]=ch
        cov=set(am.values()); mis=set(DATASET_REGISTRY.keys())-cov
        if cov: st.write('Covered: '+', '.join(sorted(cov)))
        if mis: st.write('Missing (3 samples): '+', '.join(sorted(mis)))
        if st.button('Process All',type='primary',key='mr'):
            ar={}; pr=st.progress(0); step=0
            for dk,info in DATASET_REGISTRY.items():
                fields=info['fields']; did=info['id']; h=hdr_line(pi,inst,sub,cre,did)
                ss=None
                for sn,mdk in am.items():
                    if mdk==dk: ss=sn; break
                if ss:
                    try:
                        df=pd.read_excel(xls,sheet_name=ss)
                        if len(df)==0: mr=get_samples(dk,pi,ccy); msg='Empty-3 samples'
                        else:
                            hints=DATASET_HINTS.get(dk,{}); cm=auto_detect_columns(df.columns.tolist(),hints); mapper=MAPPER.get(dk)
                            ctx={'pi':pi,'ccy':ccy,'lp':lp,'sub':sub,'cm':cm}; mr=[mapper(row,ctx) for _,row in df.iterrows()]; msg=str(len(mr))+' mapped from '+ss
                    except: mr=get_samples(dk,pi,ccy); msg='Error-3 samples'
                else: mr=get_samples(dk,pi,ccy); msg='No sheet-3 samples'
                ar[dk]={'rows':mr,'fields':fields,'header':h,'status':msg,'csv':to_csv(h,mr)}
                step+=1; pr.progress(step/len(DATASET_REGISTRY))
            st.session_state['mr']=ar; st.success('All 10 done!')
        if 'mr' not in st.session_state: return
        ar=st.session_state['mr']
        sm=[]
        for dk in DATASET_REGISTRY:
            r=ar[dk]; sm.append({'Dataset':dk,'Desc':DATASET_REGISTRY[dk]['label'],'Rows':len(r['rows']),'Cols':len(r['fields']),'Status':r['status']})
        st.dataframe(pd.DataFrame(sm),use_container_width=True)
        for dk in DATASET_REGISTRY:
            r=ar[dk]
            with st.expander(dk+' ('+str(len(r['rows']))+' rows)'):
                st.dataframe(pd.DataFrame([row[:len(r['fields'])] for row in r['rows'][:5]],columns=r['fields']),use_container_width=True)
        buf=io.BytesIO()
        with pd.ExcelWriter(buf,engine='openpyxl') as w:
            for dk in DATASET_REGISTRY:
                r=ar[dk]; n=len(r['fields']); pd.DataFrame([row[:n] for row in r['rows']],columns=r['fields']).to_excel(w,sheet_name=(dk+'_'+DATASET_REGISTRY[dk]['label'])[:31],index=False)
            pd.DataFrame(sm).to_excel(w,sheet_name='Summary',index=False)
        st.download_button('ALL_DATASETS.xlsx',buf.getvalue(),pi+sub+'_ALL.xlsx','application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        cc=st.columns(5)
        for i,dk in enumerate(DATASET_REGISTRY):
            r=ar[dk]
            with cc[i%5]: st.download_button(dk+'.csv',r['csv'],pi+sub+dk+'.csv','text/csv',key='c_'+dk)
if __name__=='__main__': main()
