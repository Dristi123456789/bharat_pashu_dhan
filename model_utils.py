# model_utils.py
import torch
import torch.nn as nn
from torchvision import transforms
from PIL import Image
import numpy as np

# Redefine SimpleCNN here (copy from train_model.py) to avoid import issues
class SimpleCNN(nn.Module):
    def __init__(self, num_classes):
        super(SimpleCNN, self).__init__()
        self.conv1 = nn.Conv2d(3, 16, 3, padding=1)
        self.pool = nn.MaxPool2d(2, 2)
        self.conv2 = nn.Conv2d(16, 32, 3, padding=1)
        self.fc1 = nn.Linear(32 * 56 * 56, 128)
        self.fc2 = nn.Linear(128, num_classes)

    def forward(self, x):
        x = self.pool(torch.nn.functional.relu(self.conv1(x)))
        x = self.pool(torch.nn.functional.relu(self.conv2(x)))
        x = x.view(-1, 32 * 56 * 56)
        x = torch.nn.functional.relu(self.fc1(x))
        x = self.fc2(x)
        return x

# Hardcode your 5 breed classes here (replace with actual names from dataset.classes)
BREED_CLASSES = [
    "Ayrshire",       # For 'ayshire'
    "Brown Swiss",    # For 'brown swiss'
    "Holstein Fries", # For 'holstein fries' (or "Holstein Friesian" if that's the full name)
    "Jersey",         # For 'jersey'
    "Red Dane"        # For 'red dane'
] # Update this list!

# Transform matching your training (resize + ToTensor)
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    # Optional: Add normalization if you used it in training (mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    # transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225]),
])

def load_model(model_path="breed_model.pth", num_classes=5):
    """
    Load the trained model.
    """
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = SimpleCNN(num_classes=num_classes)
    model.load_state_dict(torch.load(model_path, map_location=device))
    model.to(device)
    model.eval()  # Set to evaluation mode
    return model, device

def predict_breed(image, model, device):
    """
    Predict breed from a PIL Image.
    
    Args:
    image (PIL.Image): Input image.
    model: Loaded PyTorch model.
    device: torch.device.
    
    Returns:
    dict: {'breed': str, 'confidence': float}
    """
    # Preprocess
    image_tensor = transform(image).unsqueeze(0)  # Add batch dim: [1, 3, 224, 224]
    image_tensor = image_tensor.to(device)
    
    with torch.no_grad():
        outputs = model(image_tensor)
        probabilities = torch.nn.functional.softmax(outputs[0], dim=0)
        confidence, predicted_class = torch.max(probabilities, 0)
    
    breed = BREED_CLASSES[predicted_class.item()]
    return {'breed': breed, 'confidence': confidence.item() * 100}  # Confidence as %
