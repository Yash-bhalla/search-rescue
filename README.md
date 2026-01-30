## 📌 Problem Statement

This project focuses on autonomous image processing for a **Search and Rescue mission** using UAV imagery.

Each input image contains:
- **Ocean and land regions**
- **Casualties** represented by shapes:
  - ⭐ Star → Children
  - 🔺 Triangle → Elderly
  - ⬛ Square → Adults
- **Medical condition** represented by colors:
  - 🔴 Red → Severe
  - 🟡 Yellow → Mild
  - 🟢 Green → Safe
- **Three rescue camps (circular pads):**
  - Blue camp (capacity = 4)
  - Pink camp (capacity = 3)
  - Grey camp (capacity = 2)

The objective is to segment the image, detect casualties and camps, assign casualties optimally, and compute rescue efficiency.

---

## 🧠 Approach

The solution is divided into the following steps:

---

### 1️⃣ Ocean–Land Segmentation
- Image is converted from **BGR to HSV**
- Color thresholding is used to identify:
  - Ocean (blue region)
  - Land (green/brown region)
- A **semi-transparent overlay** is applied so casualty colors are preserved

---

### 2️⃣ Rescue Camp Detection
- Image is converted to grayscale
- **Hough Circle Transform** is used to detect rescue pads
- Camp color (blue / pink / grey) is identified using pixel values
- Each camp stores:
  - Assigned casualties
  - Total priority score
  - Capacity limit

---

### 3️⃣ Casualty Detection & Classification
- HSV color masking is used to detect casualties
- Contour approximation determines shape:
  - 3 sides → Triangle
  - 4 sides → Square
  - Otherwise → Star
- Emergency condition is identified from color
- **Priority score is calculated as:**
- Priority = Casualty Priority × Emergency Priority
 ### 4️⃣ Rescue Camp Assignment Logic
- Casualties are sorted by descending priority
- Camps are filled in the order **[blue, pink, grey]**
- Capacity constraints are strictly enforced
- Priority is given higher importance than distance, as required

This ensures a logical and deterministic assignment strategy.

---

### 5️⃣ Priority Ratio & Image Ranking
For each image:
- Total priority score is calculated
- **Priority Ratio (Pr)** is computed as:

Pr = (Sum of all priority scores) / (Total casualties)


- Images are sorted in descending order of Pr

---

## 📤 Output Format

For each image, the output is printed in the following format:

```text
Image_n = [ [...], [...], [...] ]      # [blue, pink, grey]
Camp_priority = [blue_sum, pink_sum, grey_sum]
Priority_ratio = total_priority / total_casualties
image_by_rescue_ratio = [image2, image1, ...]
