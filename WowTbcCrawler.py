import json
import requests
import urllib.request
#################
##
##  Run once, update ID in unknown.json, run again
##



from bs4 import BeautifulSoup
import re
import os
from threading import Thread

tire = "t8"
folder = "lists"
itemDict = {}
unknownDict = {}
knownDict = {
    'Idol of Steadfast Renewal': '40712',
    'Broach of the Wailing Night': '45820', 
    "Brooch of Nature's Mercy": '33281', 
    'The 5 Ring': '45859', 
    'Darkmoon Card: Greatness v2': '42987', 
    'Darkmoon Card: Greatness v3': '44253', 
    "Indestructible Alchemist's Stone": '44323', 
    'Murder': '40368', 
    'The Key': '37871', 
    'Pride': '40704', 
    'Sigil of Deflection': '45144', 
    'Idol of Awakening': '40342', 
    'Idol of Budding Life': '33508', 
    'Sigil of the Wild Buck': '40867', 
    "Harold's Rejuvenating Broach": '25643', 
    'Nerubian Conquerer': '39419'
}

def getId(name):
    search = name
    search.replace(" ", "+")

    if search in itemDict:
        return itemDict[search]

    if name in knownDict:
        return knownDict[name]

    url = 'https://www.wowdb.com/find'

    headers = {
        'Accept' : '*/*',
        'Accept-Language': 'en-US,en;q=0.5',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/98.0.4758.82',
    }
    parameters = {'q': search}
    content = requests.get(url, headers = headers, params = parameters).text
    findafter = "https://www.wowdb.com/items/"
    numbers = re.search(findafter+'(\d+)', content, re.IGNORECASE)
    
    numbers = re.findall(r'\d+', str(numbers)) 

    if numbers:
        itemDict[search] = numbers[2]
        return numbers[2]
    else:
        if not name in unknownDict:
            unknownDict[name] = "Unknown"
        return "Unknown"

def getClassName(classspec):
    splitted = classspec.split("-")
    className = splitted[-1].capitalize()
    if className == "Knight":
        className = splitted[-2].capitalize()+className
    return className

def getSpecName(classspec):
    splitted = classspec.split("-")
    if "dps" in splitted:
        return splitted[0].capitalize()+splitted[1].capitalize()
    if "tank" in splitted:
        return splitted[0].capitalize()+splitted[1].capitalize()
    if "beast" in splitted:
        return splitted[0].capitalize()+splitted[1].capitalize()
    return splitted[0].capitalize()

def getBisList(classspec):
    # Headers to mimic the browser
    weburl = "https://wowtbc.gg/page-data/wotlk/bis-list/"+classspec+"/page-data.json"

    headers = {
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_10_1) AppleWebKit/537.36 \
        (KHTML, like Gecko) Chrome/39.0.2171.95 Safari/537.36'
    }

    with urllib.request.urlopen(weburl) as url:
        data = json.load(url)

    return data["result"]["pageContext"]["bisList"]

def writeFile(classspec):
    
    splitted = classspec.split("-")
    filename = ""
    className = getClassName(classspec)
    specName = getSpecName(classspec)

    filename = className+specName+".lua" 
    bislist = getBisList(classspec)
    idDict = {}

    print("---------- "+className+" "+specName+" ----------")

    f = open(folder+"/"+filename, "a")
    f.write("BbisSetClass('"+className+"', '"+specName+"') \n")
    currentSlot = ""
    for item in bislist:
        try:
            slot = item["slot"].capitalize()

            #If new slot category, write it and fetch the bis item
            if currentSlot != slot:
                f.write("\n")
                f.write("-- "+slot+"\n")
                currentSlot = slot
                for i in bislist:
                    if i["slot"] == slot:
                        if i[tire]["bis"]:
                            item = i

            name = item["name"]
            where = item["source"]
            who = item["source_type"]

            # Controll that only one of each item is in the list.
            id = getId(name)
            if id in idDict:
                continue    
            idDict[id] = id
            
            writeToFile(f,id,name,where,who)
            print(className+" "+specName+" - "+id+": "+name)
        except:
            pass

    print(className+" "+specName+" Done!")

    if unknownDict:
        with open('unknown.json', 'w') as convert_file:
            convert_file.write(json.dumps(unknownDict))

    if itemDict:
        with open('items.json', 'w') as convert_file:
            convert_file.write(json.dumps(itemDict))

    f.close()

def writeToFile(f,id,name,where,who):
    start = 'BbisRegItem('
    startmid = ',"'
    middle = '","'
    end = '")'
    comment = "--"
    s = "   "
    newline = "\n"
    f.write(start+s+id+s+startmid+who+middle+where+end+s+comment+s+name+newline)

def loadItemDict():
    if os.path.exists('items.json'):
        print("Loading item ID's from last scan")
        with open('items.json') as f:
            data = f.read()
        return json.loads(data)

def loadUnknownDict():
    if os.path.exists('unknown.json'):
        print("Loading unknown ID's from last scan")
        with open('unknown.json') as f:
            data = f.read()
        return json.loads(data)

classspec = [
    "blood-tank-death-knight",
    "frost-death-knight",
    "unholy-death-knight",
    "feral-tank-druid",
    "feral-dps-druid",
    "restoration-druid",
    "beast-mastery-hunter",
    "marksmanship-hunter",
    "survival-hunter",
    "arcane-mage",
    "fire-mage",
    "frost-mage",
    "holy-paladin",
    "protection-paladin",
    "retribution-paladin",
    "discipline-priest",
    "holy-priest",
    "shadow-priest",
    "assassination-rogue",
    "combat-rogue",
    "elemental-shaman",
    "enhancement-shaman",
    "restoration-shaman",
    "demonology-warlock",
    "destruction-warlock",
    "arms-warrior",
    "fury-warrior",
    "protection-warrior",
    "balance-druid",
    "affliction-warlock",
    "combat-rogue",
]

#classspec = ["balance-druid",]

itemDict = loadItemDict()
unknownDict = loadUnknownDict()

if not os.path.exists(folder): 
    os.mkdir(folder)
thread = {}
for item in classspec:
    thread[item] = Thread(target=writeFile, args=(item, ))
    thread[item].start()    