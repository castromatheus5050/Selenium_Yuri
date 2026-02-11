
def bulshido(action1):
    preflop=["UTG","HJ","CO","BU","SB","BB"]
    preflop1=["UTG","HJ","CO","BU","SB","BB"]
    result=""
    actionupper="".join([char for char in action1 if char.isupper()])
    actionlower="".join([char for char in action1 if char.islower() or char.isnumeric()])
    actionlower=actionlower[2:]
    dicionario3bets= {"BBUTG":"12","BBHJ":"12","BBCO":"13","BBBU":"13","BBSB":"10",
                    "SBUTG":"11","SBHJ":"12","SBCO":"12","SBBU":"12",
                    "BUUTG":"7.5","BUHJ":"7.5","BUCO":"7.5",
                    "COUTG":"7.5","COHJ":"7.5",
                    "HJUTG":"7.5"}
    dicionario5bets= {"BBUTG":"22","BBHJ":"24","BBCO":"27","BBBU":"27","BBSB":"21",
                    "SBUTG":"21","SBHJ":"22","SBCO":"24","SBBU":"23",
                    "BUUTG":"20","BUHJ":"20","BUCO":"22",
                    "COUTG":"20","COHJ":"20",
                    "HJUTG":"20"}
    print(actionlower)
    if actionlower == "3b":
        action=action1[3:]
        action = "".join([char for char in action if char.isupper()])
        index=preflop.index(action)
        for i in range(index):
            result+=("F-")
            preflop.pop(0)
        result+=("R2.5-")
        action2=action1[:3]
        action2 = "".join([char for char in action2 if char.isupper()])
        index=preflop.index(action2)
        for i in range(index-1):
            result+=("F-")
        if result[-1] == "-":
            result=result[:-1]
        spot=preflop1.index(action2)
    print(actionlower)
    if actionlower == ("3betcall" or"4b"):
        if actionlower=="4b":
            prim = action1[3:]
            prim = "".join([char for char in prim if char.isupper()])
            seg = action1[:3]
            seg = "".join([char for char in seg if char.isupper()])
            action1 = (seg+"vs"+prim+"4b")
        action = action1[:3]
        action = "".join([char for char in action if char.isupper()])
        index = preflop.index(action)
        for i in range(index):
            result += ("F-")
            preflop.pop(0)
        result += ("R2.5-")
        action2 = action1[3:]
        action2 = "".join([char for char in action2 if char.isupper()])
        index = preflop.index(action2)
        for i in range(index - 1):
            result += ("F-")
        if result[-1] == "-":
            result = result[:-1]
        result+="-R"+dicionario3bets[prim+seg]
        spot=6
    if actionlower == "5b":
        prim = action1[3:]
        prim = "".join([char for char in prim if char.isupper()])
        seg = action1[:3]
        seg = "".join([char for char in seg if char.isupper()])
        action = action1[3:]
        action = "".join([char for char in action if char.isupper()])
        index = preflop.index(action)
        for i in range(index):
            result += ("F-")
            preflop.pop(0)
        result += ("R2.5-")
        action2 = action1[:3]
        action2 = "".join([char for char in action2 if char.isupper()])
        index = preflop.index(action2)
        counter=0
        for i in range(index - 1):
            counter+=1
            result += ("F-")
        result+="R"+dicionario3bets[seg+prim]+"-"
        preflop.remove(prim)
        preflop.remove(seg)
        for i in range(len(preflop)-counter):
            result+="F-"
        result+="R"+dicionario5bets[seg+prim]
        spot = 7
    if actionlower == "5betcall":
        prim = action1[3:]
        prim = "".join([char for char in prim if char.isupper()])
        seg = action1[:3]
        seg = "".join([char for char in seg if char.isupper()])
        action1 = (seg + "vs" + prim + "4b")
        action = action1[:3]
        action = "".join([char for char in action if char.isupper()])
        index = preflop.index(action)
        counter = 0
        for i in range(index):
            result += ("F-")
            counter+=1
        result += ("R2.5-")
        action2 = action1[3:]
        action2 = "".join([char for char in action2 if char.isupper()])
        index = preflop.index(action2)
        for i in range(index - 1- counter):
            counter += 1
            result += ("F-")
        result += "R" + dicionario3bets[prim + seg] + "-"
        preflop.remove(prim)
        preflop.remove(seg)
        for i in range(len(preflop) - counter):
            result += "F-"
        result += "R" + dicionario5bets[prim + seg]
        result += "-R100"
        spot = 8
    return result,spot