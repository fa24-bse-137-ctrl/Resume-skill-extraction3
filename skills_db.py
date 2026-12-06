"""Skill dictionary: group -> skills.  Format per line:  Name[: alias; alias ...]
A leading '!' makes the skill's aliases case-sensitive (e.g. SAP)."""
import re

_RAW = {
"Programming Languages": """
Python: python3
Java: java ee; j2ee; core java
JavaScript: js; ecmascript; es6
TypeScript
C++: c/c++; cpp
C#: c sharp
C: c programming; c language
R: r programming; r language; rstudio; r studio
Go: golang
Ruby: ruby on rails
PHP
Swift: swift programming; swift language
Kotlin
Scala
MATLAB
Perl
Shell Scripting: bash; shell script; unix shell; powershell
VBA: visual basic for applications; excel vba
SAS
Rust
Visual Basic: vb.net
""",
"Web & Software Development": """
HTML: html5
CSS: css3
React: reactjs; react.js
Angular: angularjs
Vue.js: vuejs
Node.js: nodejs
Django
Flask
Spring: spring boot
.NET: dotnet; asp.net
jQuery
Bootstrap
REST API: restful; rest apis; web services
Microservices
Git: github; gitlab; bitbucket; version control
Software Testing: unit testing; test automation; selenium; junit; qa testing
Web Development: web developer; full stack; front end; frontend; back end; backend
Mobile Development: android; ios development; mobile app
WordPress
Software Development: software engineering; software design; sdlc
Object-Oriented Programming: oop; object oriented
""",
"Databases & Data Engineering": """
SQL: t-sql; pl/sql; plsql
MySQL
PostgreSQL: postgres
Oracle Database: oracle db; oracle 11g; oracle 12c
SQL Server: ms sql; mssql; microsoft sql server
MongoDB
NoSQL: cassandra; dynamodb
Redis
Data Warehousing: data warehouse
ETL: informatica; ssis; talend
Data Modeling: data modelling
Snowflake
Teradata
Database Administration: dba; database management
""",
"Data Science & Analytics": """
Machine Learning: supervised learning; random forest
Deep Learning: neural network
Natural Language Processing: nlp
Computer Vision
Artificial Intelligence
TensorFlow
PyTorch
Scikit-learn: sklearn
Pandas
NumPy
Data Analysis: data analytics; analyzing data; data analyst
Data Visualization: data visualisation
Statistics: statistical analysis; statistical modeling; regression analysis
Predictive Modeling: predictive analytics
Big Data
Hadoop: hdfs; mapreduce
Spark: apache spark; pyspark
Tableau
Power BI: powerbi
Business Intelligence: bi tools; cognos; business objects; ssrs
Data Mining
A/B Testing: ab testing
Google Analytics
""",
"Cloud, DevOps & IT": """
AWS: amazon web services; ec2; s3
Azure: microsoft azure
Google Cloud: gcp
Docker
Kubernetes: k8s
Jenkins
CI/CD: continuous integration; continuous delivery
Terraform
Linux
Unix
Ansible
Networking: lan/wan; tcp/ip; network administration; routing and switching
Cybersecurity: information security; network security; infosec
Cisco
Firewall
Virtualization: vmware; hyper-v
Windows Server
Active Directory
System Administration: sysadmin; systems administration
Technical Support: help desk; helpdesk; desktop support; it support
ITIL
Troubleshooting: troubleshoot; debugging
""",
"Office & Business Tools": """
Microsoft Excel: ms excel; excel; advanced excel; pivot tables; vlookup
Microsoft Word: ms word
Microsoft PowerPoint: powerpoint; ms powerpoint
Microsoft Outlook: ms outlook
Microsoft Access: ms access
Microsoft Office: ms office; office suite; microsoft office suite
SharePoint
Jira
Confluence
Microsoft Project: ms project
Visio
!SAP: sap erp
Salesforce
CRM: customer relationship management
ERP: enterprise resource planning; peoplesoft; oracle ebs
QuickBooks: quickbooks
Google Workspace: google docs; google sheets; g suite
""",
"Project & Operations Management": """
Project Management: project manager; managing projects; project planning; project coordination; project lifecycle
Program Management
Product Management: product manager; product roadmap
Agile: agile methodology; agile development
Scrum: scrum master
Kanban
Waterfall
PMP: project management professional
Six Sigma: lean six sigma; green belt; black belt
Lean: lean manufacturing; kaizen; 5s
Process Improvement: continuous improvement; process optimization; process improvements
Strategic Planning: strategic planning; strategy development
Operations Management: operations manager; daily operations
Supply Chain: supply chain management
Logistics
Inventory Management: inventory control; inventory
Procurement: purchasing; sourcing
Quality Assurance: qa; quality control; quality management
Vendor Management: supplier management; vendor relations
Change Management
Risk Management: risk assessment; risk analysis
Budgeting: budget; budget management; budget development; budget planning
Forecasting: forecast
Stakeholder Management: stakeholder engagement; stakeholder communication
Resource Planning: resource allocation; resource management
Scheduling: schedules
""",
"Soft Skills": """
Communication: communication skills; communications; effective communication
Verbal Communication: oral communication; verbal skills
Written Communication: writing skills; written skills; report writing
Leadership: leading teams; team leadership; team lead
Teamwork: team player; team work; team-oriented; collaboration; collaborative
Problem Solving: problem solver; problem-solving skills
Critical Thinking
Analytical Skills: analytical thinking; analytical
Time Management: prioritization; prioritizing; meeting deadlines
Adaptability: flexibility; quick learner; fast learner
Creativity: creative thinking; innovative
Negotiation: negotiating; contract negotiation
Customer Service: customer support; customer satisfaction; client service; customer relations
Interpersonal Skills: people skills; relationship building; relationship management
Presentation Skills: presentations; presenting
Public Speaking
Conflict Resolution: conflict management
Decision Making
Attention to Detail: detail-oriented; detail oriented
Organizational Skills: organization skills; well organized
Multitasking: multi-tasking; multi-task; multitask
Mentoring: coaching; mentor
Active Listening
Work Ethic: strong work ethic; self-motivated; self motivated; dependable
Team Building
Bilingual: spanish speaking; fluent in spanish; multilingual
""",
"Finance & Accounting": """
Accounting: general accounting; accountant
Financial Analysis: financial analyst; financial planning
Financial Reporting: financial statements; management reporting
Auditing: audit; internal audit; internal controls
Accounts Payable
Accounts Receivable: collections
Payroll
Bookkeeping
Tax Preparation: taxes; tax returns; tax planning
GAAP: us gaap; ifrs
Account Reconciliation: reconciliation; reconciliations; bank reconciliation
General Ledger: journal entries; month-end close
Financial Modeling: financial models
Cost Accounting: cost analysis
Credit Analysis: credit risk; underwriting
Loan Processing: mortgage; lending
Investment Banking: investments; portfolio management; wealth management
Regulatory Compliance: compliance; sox; sarbanes-oxley; regulatory
AML/KYC: anti-money laundering; kyc; bsa
Cash Handling: teller; cash management
""",
"Sales & Marketing": """
Sales: selling; sales experience
Business Development: new business development
Lead Generation: prospecting; cold calling
Account Management: key accounts; client management
Marketing: marketing strategy; marketing campaigns
Digital Marketing: online marketing
SEO: search engine optimization
SEM: ppc; google adwords; adwords
Social Media: facebook; twitter; instagram; linkedin; social networking
Content Marketing: content creation; content strategy; content development
Email Marketing: email campaigns
Market Research: market analysis; competitive analysis
Brand Management: branding; brand development; brand awareness
Public Relations: media relations; press releases
Advertising: ad campaigns
Copywriting: copy writing
Event Planning: event management; event coordination
Merchandising: visual merchandising; retail sales
Customer Acquisition: customer retention
""",
"Human Resources": """
Recruiting: recruitment; recruiter; talent acquisition
Onboarding: new hire orientation
Employee Relations: labor relations; employee engagement
Performance Management: performance reviews; performance appraisal
Benefits Administration: compensation and benefits
Compensation: compensation analysis; salary administration
HRIS: workday; adp; ultipro
Training and Development: staff training; employee training; training programs; learning and development
Labor Law: employment law; fmla; eeo; ada compliance
Workforce Planning: succession planning; headcount
""",
"Design & Creative": """
Adobe Photoshop: photoshop
Adobe Illustrator: illustrator
Adobe InDesign: indesign
Adobe Creative Suite: adobe creative cloud; creative suite; adobe suite
Graphic Design: graphic designer; layout design
UI/UX Design: ux design; ui design; user experience; user interface; wireframing; wireframes
Web Design: website design
Video Editing: premiere pro; final cut; after effects
Photography
Typography
Figma
Sketch
Animation: motion graphics
3D Modeling: 3d design; 3ds max
Interior Design: space planning
Fashion Design: pattern making; garment construction; apparel design; sewing
""",
"Engineering & Technical": """
AutoCAD
SolidWorks
CAD: computer aided design; computer-aided design
PLC: programmable logic controllers; scada
Mechanical Design: mechanical engineering
Electrical Engineering: electrical systems; circuit design
HVAC
Blueprint Reading: reading blueprints; technical drawings
Manufacturing: assembly line
Welding
Preventive Maintenance: maintenance; equipment maintenance; repairs
Safety Compliance: osha; safety regulations; health and safety; safety management
Construction Management: site supervision
Cost Estimating: estimating; estimates; takeoffs
Surveying
CNC: machining; machinist
Equipment Operation: heavy equipment; forklift
Automotive Repair: auto repair; vehicle diagnostics; automotive diagnostics
Aircraft Maintenance: avionics; faa; airframe
Flight Operations: ground operations; air traffic; dispatch
""",
"Healthcare & Education": """
Patient Care: patient assessment; direct patient care; bedside
CPR: bls; acls; first aid
HIPAA
Medical Terminology
Electronic Health Records: ehr; emr; cerner
Nursing: registered nurse; nurse
Phlebotomy: venipuncture
Clinical Research: clinical trials; clinical experience
Medication Administration: pharmacology
Curriculum Development: curriculum design; lesson plans; lesson planning
Classroom Management: classroom instruction; teaching
Special Education: iep; individualized education
Tutoring: tutor
Personal Training: fitness training; group fitness; nutrition; exercise programs
Food Safety: servsafe; haccp; sanitation
Menu Planning: menu development; menu creation
Food Preparation: cooking; culinary; food prep; line cook
Catering: banquet
Kitchen Management: kitchen operations; food cost
""",
"Legal & Public Sector": """
Legal Research: westlaw; lexisnexis
Litigation: trial preparation; depositions
Contract Drafting: contract review; contract management; contracts
Legal Writing: legal drafting; briefs; pleadings
Case Management: caseload; case files
Paralegal
Grant Writing: grants; fundraising
Crop Management: crop production; agronomy; irrigation
Livestock: animal husbandry
""",
}

# Lone-word skills that are too ambiguous -> require extra regex context (optional lookarounds)
EXTRA_RULES = {
    "Microsoft Excel": dict(neg_after=r"(?:in|at|as|on|the|to|and\s+exceed)\b", neg_before=r"(?:to|can|will)\s"),
    "Java": dict(neg_after=r"(?:script)\b"),
    "Lean": dict(neg_before=r"(?:to|and|on|a)\s", neg_after=r"(?:on|toward|towards)\b"),
    "Sales": dict(),
}
# R as a bare token only inside skill lists:  "Python, R, SQL"
EXTRA_PATTERNS = {
    "R": r"(?:(?<=, )|(?<=: )|(?<=/)|(?<=\| ))R(?=\s*[,/;|]|\s+and\s+[A-Z])",
}


def _parse():
    skills = {}
    for group, blob in _RAW.items():
        for line in blob.strip().splitlines():
            line = line.strip()
            if not line:
                continue
            name, _, rest = line.partition(":")
            name = name.strip()
            cs = name.startswith("!")
            name = name.lstrip("!")
            low = (lambda x: x) if cs else (lambda x: x.lower())
            aliases = [low(name)] + [low(a.strip()) for a in rest.split(";") if a.strip()]
            skills[name] = {"group": group, "aliases": list(dict.fromkeys(aliases)), "case_sensitive": cs}
    return skills


SKILLS = _parse()
GROUPS = list(_RAW.keys())
