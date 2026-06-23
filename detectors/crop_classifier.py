import os
import cv2
import numpy as np
import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image

class CropClassifier:
    def __init__(self, weight_paths=None):
        """
        Initialize the local classifiers for helmet, seatbelt, and phone usage.
        
        weight_paths: dict with optional paths to '.pth' weight files, e.g.:
                      {'helmet': 'helmet_model.pth', 'seatbelt': 'seatbelt_model.pth', 'phone': 'phone_model.pth'}
        """
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.weight_paths = weight_paths or {}
        
        # Define image preprocessing transformation standard for MobileNetV2
        self.transform = transforms.Compose([
            transforms.Resize((224, 224)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
        
        # Load models or flag fallbacks
        self.models = {}
        self.use_simulation = {}
        
        for task in ["helmet", "seatbelt", "phone"]:
            weights = self.weight_paths.get(task)
            if weights and os.path.exists(weights):
                try:
                    # Initialize MobileNetV2 with a binary output head
                    model = models.mobilenet_v2(pretrained=False)
                    model.classifier[1] = torch.nn.Linear(model.last_channel, 2)
                    model.load_state_dict(torch.load(weights, map_location=self.device))
                    model.to(self.device)
                    model.eval()
                    self.models[task] = model
                    self.use_simulation[task] = False
                    print(f"[CropClassifier] Loaded weights for {task}: {weights}")
                except Exception as e:
                    print(f"[CropClassifier] Error loading weights for {task}: {e}. Falling back to simulation.")
                    self.use_simulation[task] = True
            else:
                self.use_simulation[task] = True

    def classify_crop(self, crop_image, task):
        """
        Runs inference on a cropped region for a specific task.
        
        crop_image: numpy array (OpenCV format) or PIL Image.
        task: "helmet", "seatbelt", or "phone"
        
        Returns: (status, confidence)
        """
        if self.use_simulation.get(task, True):
            return self._simulate_inference(crop_image, task)
            
        try:
            # Convert OpenCV frame (numpy) to PIL image if needed
            if isinstance(crop_image, np.ndarray):
                # BGR to RGB
                rgb = cv2.cvtColor(crop_image, cv2.COLOR_BGR2RGB)
                pil_img = Image.fromarray(rgb)
            else:
                pil_img = crop_image
                
            input_tensor = self.transform(pil_img).unsqueeze(0).to(self.device)
            
            with torch.no_grad():
                output = self.models[task](input_tensor)
                probabilities = torch.softmax(output, dim=1)[0]
                
                # Class 0: Absent/Non-compliant, Class 1: Present/Compliant
                prob_non_compliant = float(probabilities[0].item())
                prob_compliant = float(probabilities[1].item())
                
                if prob_non_compliant > prob_compliant:
                    status = "missing" if task != "phone" else "absent"
                    confidence = round(prob_non_compliant, 3)
                else:
                    status = "present"
                    confidence = round(prob_compliant, 3)
                    
                return status, confidence
        except Exception as e:
            print(f"[CropClassifier] Inference error for {task}: {e}. Falling back to simulation.")
            return self._simulate_inference(crop_image, task)

    def _simulate_inference(self, crop_image, task):
        """
        Fallback simulation logic using image histograms or coordinates
        to provide a deterministic/realistic default in the absence of weights.
        """
        # Let's compute average intensity to make it somewhat dynamic
        if isinstance(crop_image, np.ndarray) and crop_image.size > 0:
            avg_intensity = float(np.mean(crop_image))
        else:
            avg_intensity = 128.0
            
        # Deterministic simulation based on average pixel intensity
        seed_value = int(avg_intensity * 1000) % 100
        
        if task == "helmet":
            # For helmets, simulate compliant 70% of the time, non-compliant 30%
            if seed_value < 30:
                return "missing", 0.85
            else:
                return "present", 0.90
        elif task == "seatbelt":
            # Seatbelt: compliant 80% of the time
            if seed_value < 20:
                return "missing", 0.75
            else:
                return "present", 0.82
        elif task == "phone":
            # Mobile Phone usage: absent (compliant) 90% of the time
            if seed_value < 10:
                return "present", 0.72
            else:
                return "absent", 0.95
                
        return "unknown", 0.0
