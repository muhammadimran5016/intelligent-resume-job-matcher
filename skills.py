# Skill dictionary: standard name -> aliases. Add your own skills here.
SKILLS = {s: [] for s in """python|java|c|c++|c#|sql|html|css|php|django|flask|fastapi|react|git|docker|linux|
networking|cloud computing|data analysis|data visualization|deep learning|tensorflow|pytorch|pandas|numpy|
project management|performance management|employee relations|payroll|recruitment|training|onboarding|
communication|leadership|teamwork|problem solving|time management|customer service|sales|marketing|
negotiation|accounting|budgeting|auditing|financial reporting|financial analysis|accounts payable|
accounts receivable|forecasting|autocad|solidworks|quality assurance|curriculum development|
classroom management|lesson planning|public relations|social media|business development""".replace("\n", "").split("|")}
SKILLS.update({
    "machine learning": ["ml"], "artificial intelligence": ["ai"], "natural language processing": ["nlp"],
    "javascript": ["js"], ".net": ["dotnet", "asp.net"], "excel": ["ms excel", "microsoft excel"],
    "microsoft office": ["ms office"], "power bi": ["powerbi"], "amazon web services": ["aws"],
})
SKILLS["recruitment"] += ["recruiting"]
SKILLS["onboarding"] += ["on-boarding"]
SKILLS["customer service"] += ["client service"]
SKILLS["scikit-learn"] = ["sklearn"]
SKILLS["computer vision"] = []
for skill in """scikit-learn|computer vision|neural networks|cnn|keras|opencv|matplotlib|statistics|data science|
node.js|express|mongodb|bootstrap|tailwind|typescript|rest api|mysql|
ccna|routing|switching|tcp/ip|subnetting|firewall|network security|
cybersecurity|penetration testing|ethical hacking|
flutter|dart|android|kotlin|swift|
aws|azure|kubernetes|devops|ci/cd|figma|ui/ux""".replace("\n", "").split("|"):
    if skill != "aws":
        SKILLS.setdefault(skill, [])
SKILLS["scikit-learn"] = ["sklearn"]
SKILLS["node.js"] = ["nodejs"]
SKILLS["cnn"] = ["convolutional neural network"]
SKILLS["rest api"] = ["rest apis", "restful api"]

for skill in ["data structures", "algorithms", "object oriented programming", "operating systems",
              "technical support", "troubleshooting", "windows server", "database management"]:
    SKILLS.setdefault(skill, [])
SKILLS["object oriented programming"] = ["oop", "object-oriented programming"]
SKILLS["database management"] = ["dbms"]