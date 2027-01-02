# AI Model Report

## Model
EfficientNetB0 pretrained on ImageNet (transfer learning). The base was frozen and we trained a new 16-class output layer: 5 epochs, batch size 32, 224x224 images, class weights.

## Data
- Bell pepper: Pepper Bell Leaf Disease (Elvsava, 2026), doi 10.17632/w9drvtxg9g.1
- Chili: Chili Leaf Disease Dataset (Biswas et al., 2026), doi 10.17632/wzc6r6w5w5.3
- Onion: TOM2024, augmented set (Appiah et al., 2024), doi 10.17632/3d4yg89rtr.1
All CC BY 4.0.

Pepper and chili: 70% train, 15% validation, 15% test.
Onion: dataset train folder split 85/15 for train and validation; dataset test folder for testing.
Images: 24,181 train, 4,552 validation, 6,431 test.

## Results
Validation accuracy: 97.7%
Test accuracy: 93.6%
Macro F1: 0.961

| Class | F1 |
|---|---|
| Bell pepper: Bacterial spot | 0.982 |
| Bell pepper: Cercospora leaf spot | 0.994 |
| Bell pepper: Healthy | 0.946 |
| Bell pepper: Leaf curl | 1.000 |
| Bell pepper: Nutrition deficiency | 1.000 |
| Bell pepper: Powdery mildew | 0.983 |
| Chili: Anthracnose | 0.980 |
| Chili: Cercospora leaf spot | 0.982 |
| Chili: Healthy | 0.985 |
| Chili: Leaf curl | 1.000 |
| Onion: Alternaria | 0.799 |
| Onion: Bulb blight | 0.997 |
| Onion: Caterpillar | 0.993 |
| Onion: Fusarium | 0.863 |
| Onion: Healthy | 0.922 |
| Onion: Virosis | 0.946 |

## Limitations
- Onion images are augmented, so copies of one original may appear in both training and testing. This can inflate scores, especially for bulb blight (about 30 originals).
- Not yet tested on photos from local farms.
- Alternaria and Fusarium are the weakest classes.
