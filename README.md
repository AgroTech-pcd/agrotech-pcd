# AgroTech PCD (Group M)

**AI-powered pest and disease detection for pepper and onion farmers**

CSC 412 Course Project | Department of Computer Science, University of Uyo

## The Problem
Small-scale farmers lack affordable, timely ways to identify crop diseases and pests. Late or wrong identification causes crop loss, unnecessary pesticide use, lower yields and reduced income.

## Our Solution
AgroTech PCD (Pest Control and Diseases) is a mobile application for farmers. A farmer takes or uploads a photo of a pepper or onion plant, and the system returns the likely disease or pest, a confidence score, and expert-reviewed treatment advice. When confidence is low, the farmer is asked for a new photo or referred to an extension officer.

## Scope
- Crops: pepper and onion only
- Diseases and pests: a short list confirmed by crop experts and limited to what we have enough photos for
- Platform: Android mobile app, built with Flutter
- Connection: online, with the model hosted on a server

## How the System Learns
1. The farmer receives a result and marks it right or wrong, with an optional note.
2. Experts verify the flagged cases.
3. Verified cases are added to the training data.
4. The model is retrained and improves.

## System Flow
Farmer takes or uploads a photo, then image quality check, then AI model, then result with confidence score. High confidence shows treatment advice and saves to history. Low confidence asks for a new photo or refers to an expert.

## Tech Plan
- Model: a pretrained image model fine-tuned on our pepper and onion photos, trained on Google Colab
- Backend: a server and API that run the model
- Frontend: a Flutter mobile app
- Method: Scrum, tracked on our GitHub project board

## Teams
- Data Collection
- Machine Learning
- Backend
- App Development
- Feedback and Learning
- Documentation

## Team Lead
Victor Kingsley Ekpeyong (victorekpeyong-dev)

## Project Status
In progress. See our project board for current tasks.
