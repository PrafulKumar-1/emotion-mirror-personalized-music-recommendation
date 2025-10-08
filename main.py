
import cv2
import numpy as np
import tensorflow as tf
import random

# Load pre-trained face detection model
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')

# Define emotion classification model (simplified example)
# In a real application, this would be a trained model
def create_emotion_model():
    model = tf.keras.models.Sequential([
        tf.keras.layers.Flatten(input_shape=(48, 48, 1)), #dummy input shape
        tf.keras.layers.Dense(128, activation='relu'),
        tf.keras.layers.Dense(3, activation='softmax') # 3 emotions: happy, sad, angry
    ])
    model.compile(optimizer='adam',
                  loss='sparse_categorical_crossentropy',
                  metrics=['accuracy'])
    return model

emotion_model = create_emotion_model()

# Generate dummy weights for the emotion model
dummy_weights = [np.random.rand(*layer.get_weights()[0].shape), np.random.rand(*layer.get_weights()[1].shape)]*3
emotion_model.set_weights(dummy_weights[:6]) # set weights for the layers

# Emotion labels
emotion_labels = ['happy', 'sad', 'angry']

# Music playlists (simplified example)
music_playlists = {
    'happy': ['Happy Song 1', 'Happy Song 2', 'Happy Song 3'],
    'sad': ['Sad Song 1', 'Sad Song 2', 'Sad Song 3'],
    'angry': ['Angry Song 1', 'Angry Song 2', 'Angry Song 3']
}

# Function to predict emotion from face image
def predict_emotion(face_image):
    # Resize image to match model input size (e.g., 48x48)
    resized_face = cv2.resize(face_image, (48, 48))
    gray_face = cv2.cvtColor(resized_face, cv2.COLOR_BGR2GRAY)
    img_pixels = tf.keras.preprocessing.image.img_to_array(gray_face)
    img_pixels = np.expand_dims(img_pixels, axis=0)
    img_pixels /= 255

    # Make prediction
    predictions = emotion_model.predict(img_pixels)
    max_index = np.argmax(predictions[0])
    emotion = emotion_labels[max_index]
    return emotion

# Function to get music playlist based on emotion
def get_music_playlist(emotion):
    return music_playlists.get(emotion, ['Default Song 1', 'Default Song 2'])

# Capture video from webcam
video_capture = cv2.VideoCapture(0)

while True:
    # Capture frame-by-frame
    ret, frame = video_capture.read()

    # Convert frame to grayscale
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

    # Detect faces in the frame
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30), flags=cv2.CASCADE_SCALE_IMAGE)

    # Process each detected face
    for (x, y, w, h) in faces:
        # Extract face region
        face_image = frame[y:y+h, x:x+w]

        # Predict emotion
        emotion = predict_emotion(face_image)

        # Get music playlist
        playlist = get_music_playlist(emotion)

        # Display emotion and playlist
        cv2.putText(frame, f'Emotion: {emotion}', (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        cv2.putText(frame, f'Playlist: {playlist[0]}', (x, y+h+20), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 0, 0), 1)

        # Draw rectangle around the face
        cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)

    # Display the resulting frame
    cv2.imshow('Emotion Mirror', frame)

    # Exit on pressing 'q'
    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# When everything is done, release the capture
video_capture.release()
cv2.destroyAllWindows()