import torch
#nn.Module allows you model to have layers,weights, and defines how data flows through them.
import torch.nn as nn
import torch.nn.functional as F
from load_img import train_loader, val_loader

class SimpleCNN(nn.Module):
    def __init__(self, num_classes): # __init__ function is a default function in python that containes layers and everything.
        #super is the way of setting everything in the parent class (nn.Module) already knows how to do, and then adding my own layers.
        #num_classes means the no of categories , here it is 5. 
        super(SimpleCNN, self).__init__()# self means its the model itself.

        self.conv1 = nn.Conv2d(3, 16, 3, padding=1) 

        #Conv2d = 2D convolution layer, used for images (2D data).
        #3 is the in_channels , colurs inside the image (R,G,B), these are the standered colours. 
        #16 is th out_channels, the features it need to find , diffrence in the mimages, it can be more than 16 or less too.
        # the last 3 is the kernal_soze, size of the small window , it looks th eimage at.
    
    #    padding=1 ,When you apply a 3/3 filter to an image, 
     #   it slightly shrinks the size of the image,
      #  So, if you have many layers, your image will keep shrinking
       # Thats why we use padding=1, which means
        #Add a 1-pixel border around the image so that the size stays the same.

        
        self.pool = nn.MaxPool2d(2, 2)

        #pooling means taking out the strongest or the maximum feature from the matices of the image 
        #here the 2, 2 is is the 2*2 martices 
        # 1 3 2 4
        # 5 6 2 1               after pooling out its 6 4
        # 0 1 3 2                                     4 3
        # 2 4 1 0

        self.conv2 = nn.Conv2d(16, 32, 3, padding=1)

        #in the layer 2 , the 16 means the diffrent features from layer 1 and finding 32 more feature from those 16.

        self.fc1 = nn.Linear(32 * 56 * 56, 128)
        #FC1 combines all the features and learns meaningful combinations of them.
        #FC2 then takes those meaningful combinations and makes the final decision.
        
        self.fc2 = nn.Linear(128, num_classes)
        #this 128 can me more or less , is just that after everything , it will be compressed into 128 neurons. 

    def forward(self, x):
        # This function defines the forward pass of the neural network.
        # It specifies how the input 'x' flows through each layer to produce the output.
        
        x = self.pool(F.relu(self.conv1(x)))
        # Step 1:
        # Apply the first convolutional layer 'conv1' on input 'x'. input image [3, 224, 224] Produces [16, 224, 224]
        # 'F.relu' applies the ReLU activation function to introduce non-linearity. It turns all negative values into 0.
        # 'self.pool' (usually MaxPool) reduces the spatial dimensions (height and width) of the feature maps.
        # x = [16, 112, 112] 
        
        x = self.pool(F.relu(self.conv2(x)))
        # Step 2:
        # Apply the second convolutional layer 'conv2' on the output from previous step. input [16, 224, 224] produces [32, 112, 112].
        # Again, use ReLU activation.
        # Pooling is applied to further reduce the size of the feature maps.
        #x = [32, 56, 56]
        
        x = x.view(-1, 32 * 56 * 56)
        # Step 3:
        # Flatten the 3D feature maps into a 1D vector for the fully connected layers.
        # '-1' means the batch size is inferred automatically.
        # '32 * 56 * 56' is the total number of features after conv and pooling layers.
        
        x = F.relu(self.fc1(x))
        # Step 4:
        # Pass the flattened vector through the first fully connected (linear) layer 'fc1'.
        # ReLU activation is applied to introduce non-linearity.
        
        x = self.fc2(x)
        # Step 5:
        # Pass the output from fc1 to the second fully connected layer 'fc2'.
        # This layer produces the final output (e.g., class scores in classification).
        
        return x
        # Step 6:
        # Return the output. If this is for classification, 'x' contains raw scores (logits) for each class.

model = SimpleCNN(num_classes=5)  # 5 breeds

# Quick test to check if the model runs


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
model = model.to(device)  # move model to GPU if available

# Take one batch of images from the train_loader
images, labels = next(iter(train_loader))
images, labels = images.to(device), labels.to(device)  # move data to same device as model

# Forward pass
outputs = model(images)
print("Output shape:", outputs.shape)  # should be [batch_size, num_classes]

# Optional: check a few predictions
_, predicted = torch.max(outputs, 1)
print("Predicted classes:", predicted)



