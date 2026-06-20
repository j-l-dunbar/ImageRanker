import matplotlib.pyplot as plt
import numpy as np
import datetime
import os

### Setup Dataframe
# Check the folder for valid images
def check_for_imgs(target_path, valid_img_types=['.jpeg', '.jpg', '.png', '.webp']):
    ''' find all the valid images in the target path '''
    ### find all acceptable matching files
    for root, dirs, files in os.walk(target_path):
        imgs_in_target = [name for name in files if os.path.basename(name) in valid_img_types]
    return imgs_in_target

# Check if there's a 'ratings.csv' file
def check_for_ratings(target_path, fname_ratings='ratings.csv'):
    ''' look for ratings.csv file '''
    fpath_ratings = os.path.join(target_path, fname_ratings)
    ratings_in_target =  os.path.exists(fpath_ratings)
    return ratings_in_target

## If not, make 'ratings.csv'
def create_ratings_file():
    ''' if ratings.csv doesn't exist, make the file '''
    ### TODO How many columns should this have? Is there more data than just the raw score I should keep track of? 
    ####    - file_name, rating, date_added, times_checked, checked_against? (this might get too big, could be better than the hash table?)
    ## If not, populate the ratings file with default scores (1000)
    # TODO funciton that adds images missing from the ratings file
    ratings = {}
    return ratings

# Check if all the files are present in ratings.csv
def validate_ratings(image_list, ratings):
    ''' see if all the images are present in the ratings.csv file '''
    # TODO check ratings file to see all items in image_list are present
    all_imgs_present_bool = True
    return all_imgs_present_bool

def imgs_missing_rating(image_list, ratings):
    ''' all the images that do not have an entry in the ratings file '''
    rated = ratings.keys()
    missing_imgs = []
    for im in image_list: 
        if im not in rated:
            missing_imgs.append(im)
    return missing_imgs

## If not, populate the ratings file with default scores (1000)
def populate_missing_imgs(image_list, ratings, alt_ratings, default_score=1000):
    ''' add all files missing files to the ratings.csv file with a default score '''
    missing_imgs = imgs_missing_rating(image_list, ratings)
    alt_count = 0
    missing_count  = 0
    for filename in missing_imgs:
        if filename in alt_ratings:
            if alt_ratings[filename][0]==0:
                ratings[filename] = [default_score, datetime.date(), 1]
            elif len(alt_ratings[filename])==4:
                ratings[filename] = alt_ratings[filename]
            elif len(alt_ratings[filename])==1:
                ratings[filename] = [alt_ratings[filename], datetime.date(), 1] 
            alt_count += 1
        else: 
            missing_count += 1
            print(f'{filename} added')
            ratings[filename] = [default_score, datetime.date(), 1]
    if alt_count>0: print(f'{alt_count=}')
    if missing_count>0: print(f'{missing_count=}')
    return ratings


def save_updated_ratings(ratings, target_path, fname_ratings='ratings.csv'):
    ratings_file = os.path.join(target_path, fname_ratings)
    # TODO this is brutally slow -- I should replace this with a pandas dataframe to csv instead
    with open(ratings_file, 'w', newline='') as f:
        for filename, rating in ratings.items():
            writer = csv.writer(f)
            writer.writerow(['filename', 'rating'])
            for filename, rating in ratings.items():
                writer.writerow([filename, rating])

import pandas as pd
def read_csv_df(target_path, fname_ratings):
    ''' read in the ratings file as a csv to a pandas dataframe '''            
    fpath_ratings = os.path.join(target_path, fname_ratings)
    if os.path.exists(fpath_ratings):
        with open(fpath_ratings) as f: 
            df_ratings = pd.read_csv(f)
    df_ratings = df_ratings[df_ratings.rating !=0]
    return df_ratings

# Show historgram of scores
def show_score_hist(ratings_array, centres_w_amp, bins=300):
    ''' show a historgram of all the ratings in the ratings.csv file '''
    hist_counts, hist_bins = np.histogram(ratings_array, bins=bins)
    fig_score_hist = plt.stairs(hist_counts, hist_bins)
    for i, [centre_val, amplitude] in enumerate(centres_w_amp):
        in_range = ratings_array[ratings_array.rating.between(centre_val-amplitude, centre_val+amplitude)].shape[0]
        print(f'{in_range} in span_{i}')
        if i==0: 
            plt.text(x=centre_val, y=0, s=in_range, size=10,
                    horizontalalignment='center', 
                    verticalalignment='bottom')
        else: 
            plt.text(x=centre_val, y=0, s=f'span_{i}', size=10,
                    horizontalalignment='center', 
                    verticalalignment='bottom')
        plt.axvline(x=centre_val, c='r', alpha=0.2)
        plt.axvline(x=centre_val+amplitude, c='g', alpha=0.2)
        plt.axvline(x=centre_val-amplitude, c='g', alpha=0.2)     
    return fig_score_hist

def init_img_ratings(target_path):
    image_list = check_for_imgs(target_path)
    if not check_for_ratings(target_path):
        ratings = create_ratings_file()
    if not validate_ratings(image_list, ratings):
        populate_missing_imgs(image_list, ratings)
    show_score_hist(ratings)
    return image_list, ratings






### Select a batch of images
def define_score_window(centre, amplitude):
    ### TODO how should this be constrained? in the mockup, the centre score is set and a window around it is defined (centre && amplitude, respectively)
    max_score = centre + amplitude
    min_score = centre - amplitude
    return [max_score, min_score]

def slice_valid_imgs(score_windows):
    ''' find all images that are within the valid score window '''
    for window in score_windows:
        pass # TODO need to find a way to slice the images based on their ratings (for multiple valid windows)
    valid_images = [] # all imges wihtin any of the score windows
    return valid_images

def select_batch(valid_images, group_size, score_window):
    ''' select a subset of all the valid images to be compared to each other as a batch '''
    batch_imgs = np.random.Generator.choice(valid_images, group_size) 
    return batch_imgs

def make_image_batch(image_list, target_areas, group_size=100):
    score_windows = [define_score_window(centre, amplitude) for [centre, amplitude] in target_areas]
    valid_images = slice_valid_imgs(score_windows)
    batch_imgs = select_batch(valid_images, group_size)
    return batch_imgs


### Score Pairs Within Batch Images
checked_hash = [] # hash representing image pairs that have already been checked
def choose_img_pair(img_batch, checked_hash):
    ''' choose 2 images to be compared, that haven't yet beeen compared '''
    img1, img2 = ['',''] # TODO random selection funciton
    return img1, img2

def gen_pair_hash(img1, img2, checked_hash):
    ''' Adds the hash of the two images being compared to the hash table'''
    hashed_pair = '' # TODO funciton that combines the two image names, such that the pair can be easily ID'd, regardless of order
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
