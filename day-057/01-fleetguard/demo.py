from fleetguard import score, alert
baseline=[20,21,20,19,20,21,19]
for value in [20,21,35]:
    print({"temperature":value,"score":round(score(baseline,value),2),"alert":alert(baseline,value)})
