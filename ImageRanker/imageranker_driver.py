from imageranker_utils import *

# Check the folder for valid images
def check_for_imgs():
    ### define valid image types
    ### find all acceptable matching files
    pass

# Check if there's a 'ratings.csv' file
def check_for_ratings():
    ''' look for ratings.csv file '''
    pass

## If not, make 'ratings.csv'
def create_ratings_file():
    ''' if ratings.csv doesn't exist, make the file '''
    ### TODO How many columns should this have? Is there more data than just the raw score I should keep track of? 
    ## If not, populate the ratings file with default scores (1000)
    pass

# Check if all the files are present in ratings.csv
def validate_ratings():
    ''' see if all the images are present in the ratings.csv file '''
    pass

## If not, populate the ratings file with default scores (1000)
def populate_missing_imgs(default_score=1000):
    ''' add all files missing files to the ratings.csv file with a default score '''
    ### TODO I need to make this faster than it is implemented in the mockup
    pass

# Show historgram of scores
def show_score_hist():
    ''' show a historgram of all the ratings in the ratings.csv file '''
    pass

# Start ranking images
## Select a batch of images
def select_batch_imgs(images, group_size, score_window):
    ''' select a subset of all the images to be compared to each other as a batch '''
    ### TODO how should this be constrained? in the mockup, the centre score is set and a window around it is defined (centre && amplitude, respectively)
    pass

checked_hash = [] # hash representing image pairs that have already been checked
def choose_img_pair(img_batch, checked_hash):
    ''' choose 2 images to be compared, that haven't yet beeen compared '''
    img1, img2 = ['',''] # TODO random selection funciton
    return img1, img2

def gen_pair_hash(img1, img2, checked_hash):
    ''' Adds the hash of the two images being compared to the hash table'''
    hashed_pair = '' # funciton that combines the two image names, such that the pair can be easily ID'd, regardless of order
    checked_hash.append(hashed_pair)
    return checked_hash

def score_img_pair(img1, img2, ratings):
    ''' show the two images, wait for user input, select winner/loser '''
    # TODO show two images
    # TODO prompt user for selection
    winner = '' # the image selected
    loser = '' # the image not selected 
    return winner, loser

def update_scores(img1, img2, ratings):
    ''' increase winner's score, decrease loser's score '''
    pass

