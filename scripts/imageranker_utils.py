import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import time
import atexit
import os
import csv
from functools import lru_cache
from PIL import Image, ImageOps
from matplotlib.backend_bases import KeyEvent

### Setup Dataframe
def check_for_imgs(target_path, valid_img_types=['.jpeg', '.jpg', '.png', '.webp']):
    ''' find all the valid images in the target path '''
    ### find all acceptable matching files
    for root, dirs, files in os.walk(target_path):
        imgs_in_target = [name for name in files if os.path.splitext(name)[-1] in valid_img_types]
    return imgs_in_target

def get_ratings_file(ratings_path, ratings={}):
    if os.path.exists(ratings_path):
    #     with open(ratings_path, 'r') as f:
    #         reader = csv.reader(f)
    #         next(reader)  # Skip header
    #         for row in reader:
    #             filename, rating = row
    #             ratings[filename] = float(rating)
    # print(f'{len(ratings.keys())} entries')
        ratings = read_csv_df(ratings_path)
    return ratings

# def imgs_missing_rating(image_list, ratings):
#     ''' all the images that do not have an entry in the ratings file '''
#     rated = ratings.filename
#     missing_imgs = []
#     for im in image_list: 
#         if im not in rated:
#             missing_imgs.append(im)
#     return missing_imgs

def populate_missing_imgs(image_list, ratings, alt_ratings, default_score=1000):
    ''' add all files missing files to the ratings.csv file with a default score '''
    alt_count = 0
    missing_count  = 0
    for filename in image_list:
        if filename in ratings.filename:
            pass
        elif filename in alt_ratings:
            if alt_ratings.filename==0:
                ratings.filename = default_score # TODO include date_added and times_checked to the dataframe 
            else: 
                ratings.filename = alt_ratings.filename
            alt_count += 1
        else: 
            missing_count += 1
            print(f'{filename} added')
            ratings.filename = default_score
    if alt_count>0: 
        print(f'{alt_count=}')
    if missing_count>0: 
        print(f'{missing_count=}')
    return ratings, alt_count+missing_count

def save_updated_ratings(ratings, ratings_path):
    # with open(ratings_path, 'w', newline='') as f:
    #     writer = csv.writer(f)
    #     writer.writerow(['filename', 'rating'])
    #     writer.writerows(ratings.items())
    ratings.to_csv(ratings_path, header=['filename', 'rating'], index=False)

def read_csv_df(ratings_path, df_ratings=pd.DataFrame()):
    ''' read in the ratings file as a csv to a pandas dataframe '''            
    if os.path.exists(ratings_path):
        with open(ratings_path) as f: 
            df_ratings = pd.read_csv(f)
            df_ratings = df_ratings[df_ratings.rating !=0]
    else:       
        print('No Ratings Defined')
    return df_ratings

def show_score_hist(df_ratings, centres_w_amp, bins=300):
    ''' show a historgram of all the ratings in the ratings.csv file '''
    hist_counts, hist_bins = np.histogram(df_ratings.rating, bins=bins)
    fig_score_hist = plt.stairs(hist_counts, hist_bins)
    for i, [centre_val, amplitude] in enumerate(centres_w_amp):
        in_range = df_ratings[df_ratings.rating.between(centre_val-amplitude, centre_val+amplitude)].shape[0]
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
    plt.show()
    return fig_score_hist

def init_img_ratings(target_path, centres_w_amp, fname_ratings='ratings.csv', fname_alt_ratings='ratings - Copy.csv'):
    image_list = check_for_imgs(target_path)
    ratings_path = os.path.join(target_path, fname_ratings)
    alt_ratings_path = os.path.join(target_path,fname_alt_ratings)
    ratings = get_ratings_file(ratings_path, ratings=pd.DataFrame(header=['filename', 'ratings']))
    alt_ratings = get_ratings_file(alt_ratings_path, ratings=pd.DataFrame(header=['filename', 'ratings']))
    ratings, count = populate_missing_imgs(image_list, ratings, alt_ratings)
    save_updated_ratings(ratings, ratings_path)
    # df_ratings = read_csv_df(ratings_path)
    show_score_hist(ratings, centres_w_amp)
    return image_list, ratings




### Select a batch of images
def define_score_window(centre, amplitude):
    max_score = centre + amplitude
    min_score = centre - amplitude
    return [min_score, max_score]

def slice_valid_imgs(ratings, score_windows, valid_images=[]):
    ''' find all images that are within the valid score window '''
    # for img in ratings.keys():
    #     if any(lower <= ratings[img] <= upper for (lower, upper) in score_windows):
    #         valid_images.append(img)
    valid_images = ratings.copy()
    for window in score_windows:
        print(valid_images.shape)
        valid_images = valid_images.ratings.between(*window)
    print(f'{valid_images.shape=}')
    return valid_images

def select_batch(valid_images, group_size):
    ''' select a subset of all the valid images to be compared to each other as a batch '''
    if valid_images.size[0]<=group_size:
        return valid_images
    return pd.DataFrame.sample(n=group_size)
    # chose_these = np.random.choice(len(valid_images), group_size) 
    # return [valid_images[i] for i in chose_these]

def make_image_batch(ratings, target_areas, group_size=100, retrys=15):
    score_windows = [define_score_window(centre, amplitude) for [centre, amplitude] in target_areas]
    valid_images = slice_valid_imgs(ratings, score_windows)
    batch_imgs = select_batch(valid_images, group_size)
    if len(batch_imgs)<group_size and retrys>0: 
        target_areas = [(centre, (amplitude+1)*1.25) for [centre, amplitude] in target_areas]
        batch_imgs = make_image_batch(ratings, target_areas, group_size, retrys-1)
    return batch_imgs





### Score Pairs Within Batch Images
def choose_img_pair(img_batch):
    ''' choose 2 images to be compared, that haven't yet beeen compared '''
    # img1, img2 = np.random.permutation(img_batch)[:2]
    img1, img2 = img_batch.sample(n=2)
    return img1, img2

def gen_pair_hash(img1, img2):
    ''' Adds the hash of the two images being compared to the hash table'''
    hashed_pair = frozenset((img1, img2))
    return hashed_pair

def setup_plots(fullscreen=True, vertical=False, face_color='k'):
    fig, axes = plt.subplots(ncols=2, nrows=1, figsize=(20, 10))    
    if vertical: fig, axes = plt.subplots(ncols=1, nrows=2, figsize=(19, 23))    
    fig.patch.set_facecolor(face_color) 
    plt.subplots_adjust(left=0.05, bottom=0.05, right=0.95, top=0.95, wspace=0.05, hspace=0.05)
    if fullscreen:
        mng = plt.get_current_fig_manager()
        mng.full_screen_toggle()
    plt.rcParams['image.cmap'] = 'gray'
    return fig, axes

def expected_score(rating1, rating2):
    return (1 / (1 + 10 ** ((rating2 - rating1) / 400)))

def update_scores(winner, loser, ratings, k=32):
    ''' core function to update the ratings after each comparisson '''
    rating_winner = ratings.loc(ratings.filename==winner).rating
    rating_loser = ratings.loc(ratings.filename==loser).rating
    expected_winner = expected_score(rating_winner, rating_loser)
    expected_loser = expected_score(rating_loser, rating_winner)
    ratings.loc(ratings.filename==winner).rating = (rating_winner + k * (1 - expected_winner))
    ratings.loc(ratings.filename==loser).rating = (rating_loser + k * (0 - expected_loser))
    return ratings

global release_times 
release_times ={}
def on_key_press(event: KeyEvent, repeat_threshold=0.05):
    global keypressed
    keypressed = event.key
    current_time = time.time()
    last_release = release_times.get(keypressed, 0)
    if (current_time - last_release) < repeat_threshold: 
        return
    global real_keypress 
    real_keypress = True

def on_key_release(event: KeyEvent):
    key = event.key
    release_times[key] = time.time()

@lru_cache(maxsize=64)
def load_image(im_path):
    img = Image.open(im_path)
    return ImageOps.exif_transpose(img)

def update_images(fig, axes, image1, image2, ratings, target_path, i, update_strength, 
                  text_color='k', face_color='k', fname_ratings='ratings.csv'):
    ax1, ax2 = axes
    image1_path = os.path.join(target_path, image1)
    image2_path = os.path.join(target_path, image2)
    fig.patch.set_facecolor(face_color) 
    try:
        image1_data = load_image(image1_path)
        ax1.imshow(image1_data)
    except:
        print(f'could not display image {image1=}...')
        i -=1
        return i
    try:
        image2_data = load_image(image2_path)
        ax2.imshow(image2_data)
    except:
        print(f'could not display image {image2=}...')
        i -=1
        return i
    ax1.set_title(f"{image1[:21]}", c=text_color)
    ax2.set_title(f"{image2[:21]}", c=text_color)
    fig.canvas.draw()
    fig.show()

    # Wait for user input
    global real_keypress 
    real_keypress = False
    fig.canvas.mpl_connect('key_press_event', on_key_press)
    fig.canvas.mpl_connect('key_release_event', on_key_release)
    fig.waitforbuttonpress()

    if not real_keypress: 
        raise Exception('Key held for too long.')
    # score pair
    if keypressed in ["left", 'j', 'd', '-', '1']: 
        ratings = update_scores(image1, image2, ratings, k=update_strength)
    elif keypressed in ["right", 'k', 'f', '=', '2']:
        ratings = update_scores(image2, image1, ratings, k=update_strength)
    # delete selected image
    elif keypressed == ',':
        print(f'removing {image1=}')
        ratings = update_scores(image2, image1, ratings, k=update_strength)
        ratings.loc(ratings.filename==image1) =0
        os.remove(image1_path)
        return image1
    elif keypressed == '.':
        print(f'removing {image2=}')
        ratings = update_scores(image1, image2, ratings, k=update_strength)
        ratings.loc(ratings.filename==image2) =0
        os.remove(image2_path)
        return image2
    # skip scoring pair
    elif keypressed in ['up', 'backspace', '`']:
        print(f"\t{image1, image2}")
        return None 
    # exit program
    else:
        exit()
    return None

if __name__=='__main__':
    checked_hash = [] # hash representing image pairs that have already been checked
    deleted = []
    target_path = './test_images'
    fname_ratings = 'ratings.csv'
    centres_w_amp = [[1000,16], [1100, 32]]
    image_list, ratings = init_img_ratings(target_path, centres_w_amp, fname_ratings)
    ratings_path = os.path.join(target_path, fname_ratings)
    atexit.register(save_updated_ratings, ratings, ratings_path)
    # score_windows = [define_score_window(*score_window) for score_window in centres_w_amp]
    rounds=5
    pairs_per_round = 5
    for round in range(1,rounds+1):    
        batch_imgs = make_image_batch(ratings, centres_w_amp, group_size=20)

        fig, axes = setup_plots(fullscreen=False)
        checked_hash = set()
        pairs_checked = 0
        for _ in range(100):
            img1, img2 = choose_img_pair(batch_imgs)
            hashed = gen_pair_hash(img1, img2)
            if hashed not in checked_hash: 
                pairs_checked+=1
                checked_hash.add(hashed)
                update_images(fig, axes, img1, img2, ratings, target_path, i=0, update_strength=64)
            if pairs_checked>=pairs_per_round:
                break
        print(f'Finished Round {round}')

