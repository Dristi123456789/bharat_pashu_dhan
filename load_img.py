import torch
from torchvision import datasets, transforms
from torch.utils.data import DataLoader

# Path to your dataset
data_dir = "dataset"

# Transform the images (make them same size, convert to numbers)
# transforms.compose([]) is for doing two or more things at the same time 
# transforms.Resize is for resizing the image. 
#transforms.ToTensor is for converting the resized image into tensorflow which is matrices. 
transform = transforms.Compose([
    transforms.Resize((224, 224)),  # all images same size
    transforms.ToTensor(),          # convert images to numbers
])


# 3️⃣ Load dataset (PyTorch will automatically give labels based on folder names)
#datasets.ImageFolder reads all the image form the dataset
#transform=transform means apply all the tranformation first then read the image
dataset = datasets.ImageFolder(root=data_dir, transform=transform)

# 4️⃣ Split into train set and validation set
# the train_size means it will use 80 percent of the dataset images for traning itself. 
# val_size means it will use the rest for testing itself , whether it is right or not. 
train_size = int(0.8 * len(dataset))
val_size = len(dataset) - train_size
#torch.utils.data.random_split , function that randomly divides into two part.
train_dataset, val_dataset = torch.utils.data.random_split(dataset, [train_size, val_size])

# 5️⃣ Create "batches" to feed into the model
# here the batch_size=32 means it will look at 32 images at one time. it can be more or less too.
#suffle=True means it will suffle ll the images you have uploded and then work. 
train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
val_loader = DataLoader(val_dataset, batch_size=32)

print("Number of training images:", len(train_dataset))
print("Number of validation images:", len(val_dataset))
