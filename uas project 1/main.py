import cv2
import numpy as np
import os
import math

CASUALTY_PRIORITY = {"star":3,"triangle":2,"square":1}
EMERGENCY_PRIORITY = {"red":3,"yellow":2,"green":1}
CAMP_CAPACITY = {"blue":4,"pink":3,"grey":2}

def segment_land_ocean(img):
    hsv=cv2.cvtColor(img,cv2.COLOR_BGR2HSV)
    ocean=cv2.inRange(hsv,(90,50,50),(140,255,255))
    land=cv2.inRange(hsv,(25,40,40),(90,255,255))
    out=img.copy()
    out[ocean>0]=out[ocean>0]*0.5+np.array([255,0,0])*0.5
    out[land>0]=out[land>0]*0.5+np.array([0,255,255])*0.5
    return out.astype(np.uint8)

def detect_rescue_pads(img):
    pads=[]
    gray=cv2.GaussianBlur(cv2.cvtColor(img,cv2.COLOR_BGR2GRAY),(9,9),1)
    circles=cv2.HoughCircles(gray,cv2.HOUGH_GRADIENT,1,50,param1=50,param2=30,minRadius=20,maxRadius=60)
    if circles is not None:
        for x,y,r in np.uint16(np.around(circles))[0]:
            b,g,rc=img[y,x]
            if b>g and b>rc: c="blue"
            elif rc>g: c="pink"
            else: c="grey"
            pads.append({"color":c,"assigned":[],"priority":0})
    return pads

def detect_casualties(img):
    hsv=cv2.cvtColor(img,cv2.COLOR_BGR2HSV)
    mask=(cv2.inRange(hsv,(0,70,50),(10,255,255))|
          cv2.inRange(hsv,(170,70,50),(180,255,255))|
          cv2.inRange(hsv,(20,100,100),(35,255,255))|
          cv2.inRange(hsv,(40,50,50),(80,255,255)))
    cnts,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    casualties=[]
    for c in cnts:
        if cv2.contourArea(c)<200: continue
        peri=cv2.arcLength(c,True)
        a=cv2.approxPolyDP(c,0.04*peri,True)
        shape="triangle" if len(a)==3 else "square" if len(a)==4 else "star"
        x,y,w,h=cv2.boundingRect(c)
        b,g,r=img[y+h//2,x+w//2]
        emer="red" if r>g and r>b else "green" if g>r and g>b else "yellow"
        casualties.append({
            "shape":shape,
            "emergency":emer,
            "score":CASUALTY_PRIORITY[shape]*EMERGENCY_PRIORITY[emer]
        })
    return casualties

def assign_casualties(casualties,pads):
    casualties.sort(key=lambda x:-x["score"])
    order=["blue","pink","grey"]
    for c in casualties:
        for col in order:
            p=next((x for x in pads if x["color"]==col),None)
            if p and len(p["assigned"])<CAMP_CAPACITY[col]:
                p["assigned"].append(c)
                p["priority"]+=c["score"]
                break



IMG_DIR="images"
OUT_DIR="output"
os.makedirs(OUT_DIR,exist_ok=True)

results=[]

for name in os.listdir(IMG_DIR):
    img=cv2.imread(os.path.join(IMG_DIR,name))
    if img is None: continue

    cv2.imwrite(os.path.join(OUT_DIR,"seg_"+name),segment_land_ocean(img))

    pads=detect_rescue_pads(img)
    casualties=detect_casualties(img)
    assign_casualties(casualties,pads)

    image_n=[]
    camp_priority=[]
    total=0
    count=0

    for col in ["blue","pink","grey"]:
        p=next((x for x in pads if x["color"]==col),None)
        lst=[]
        if p:
            for c in p["assigned"]:
                lst.append([CASUALTY_PRIORITY[c["shape"]],
                            EMERGENCY_PRIORITY[c["emergency"]]])
                total+=c["score"]
                count+=1
            camp_priority.append(p["priority"])
        else:
            camp_priority.append(0)
        image_n.append(lst)

    pr=round(total/max(count,1),3)

    print("\nImage:",name)
    print("Image_n =",image_n)
    print("Camp_priority =",camp_priority)
    print("Priority_ratio =",f"{total}/{count} = {pr}")

    results.append((name,pr))

results.sort(key=lambda x:x[1],reverse=True)
print("\nimage_by_rescue_ratio = [",", ".join([r[0] for r in results]),"]")
