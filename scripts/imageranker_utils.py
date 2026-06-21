import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import time
import atexit
import os
from functools import lru_cache
from PIL import Image, ImageOps
from matplotlib.backend_bases import KeyEvent

### Setup Dataframe
def check_for_imgs(target_path, valid_img_types=['.jpeg', '.jpg', '.png', '.webp']):
    ''' find all the valid images in the target path '''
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
        if filename in ratings['filename'].values:
            pass
        elif filename in alt_ratings['filename'].values:
            print(f'{filename} found in alt_ratings')
            alt_rating = alt_ratings.loc[alt_ratings['filename']==filename, 'rating'].iloc[0]
            score = default_score if alt_rating == 0 else alt_rating
            new_row = pd.DataFrame({'filename':[filename], 'rating':[score]})
            ratings = pd.concat([ratings, new_row], ignore_index=True)
            alt_count+=1
        else:
            new_row = pd.DataFrame({'filename':[filename], 'rating':[default_score]})
            ratings = pd.concat([ratings, new_row], ignore_index=True)
            missing_count+=1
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
    ratings.to_csv(ratings_path, columns=['filename', 'rating'], index=False)

def read_csv_df(ratings_path, df_ratings=pd.DataFrame()):
    ''' read in the ratings file as a csv to a pandas dataframe '''            
    if os.path.exists(ratings_path):
        with open(ratings_path) as f: 
            df_ratings = pd.read_csv(f)
    else:       
        print('No Ratings Defined')
    return df_ratings

def show_score_hist(df_ratings, centres_w_amp, bins=300):
    ''' show a historgram of all the ratings in the ratings.csv file '''
    df_ratings = df_ratings[df_ratings.rating !=0]
    hist_counts, hist_bins = np.histogram(df_ratings.rating, bins=bins)
    fig_score_hist = plt.stairs(hist_counts, hist_bins)
    for i, [centre, ampli] in enumerate(centres_w_amp):
        in_range = df_ratings[df_ratings.rating.between(centre-ampli, centre+ampli)].shape[0]
        print(f'{in_range} in span_{i}')
        if i==0: 
            plt.text(x=centre, y=0, s=in_range, size=10,
                    horizontalalignment='center', 
                    verticalalignment='bottom')
        else: 
            plt.text(x=centre, y=0, s=f'span_{i}', size=10,
                    horizontalalignment='center', 
                    verticalalignment='bottom')
        plt.axvline(x=centre, c='r', alpha=0.2)
        plt.axvline(x=centre+ampli, c='g', alpha=0.2)
        plt.axvline(x=centre-ampli, c='g', alpha=0.2)     
    plt.show()
    return fig_score_hist

def init_img_ratings(target_path, centres_w_amp, fname_ratings='ratings.csv', fname_alt_ratings='ratings - Copy.csv'):
    image_list = check_for_imgs(target_path)
    ratings_path = os.path.join(target_path, fname_ratings)
    alt_ratings_path = os.path.join(target_path,fname_alt_ratings)
    ratings = get_ratings_file(ratings_path, ratings=pd.DataFrame(columns=['filename', 'rating']))
    alt_ratings = get_ratings_file(alt_ratings_path, ratings=pd.DataFrame(columns=['filename', 'rating']))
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

def slice_valid_imgs(ratings, score_windows):
    ''' find all images that are within the valid score window '''
    mask = pd.Series(ratings.filename=='') # TODO this should be something like np.oneslike...
    print(f'{mask.shape=}')
    for (lo, hi) in score_windows:
        mask |= ratings.rating.between(lo, hi) # or/equals -- included if true in either case
    return ratings[mask]

def select_batch(valid_images, group_size):
    ''' select a subset of all the valid images to be compared to each other as a batch '''
    if valid_images.shape[0]<=group_size:
        return valid_images
    return valid_images.sample(n=group_size)
    # chose_these = np.random.choice(len(valid_images), group_size) 
    # return [valid_images[i] for i in chose_these]

def make_image_batch(ratings, target_areas, group_size=100, retrys=15):
    score_windows = [define_score_window(centre, amplitude) for [centre, amplitude] in target_areas]
    valid_images = slice_valid_imgs(ratings, score_windows)
    batch_imgs = select_batch(valid_images, group_size)
    if len(batch_imgs)<group_size and retrys>0: 
        print("Couldn't find sufficient images...")
        target_areas = [(centre, (amplitude+1)*1.25) for [centre, amplitude] in target_areas]
        batch_imgs = make_image_batch(ratings, target_areas, group_size, retrys-1)
    return batch_imgs





### Score Pairs Within Batch Images
def choose_img_pair(batch_imgs):
    ''' choose 2 images to be compared, that haven't yet beeen compared '''
    # img1, img2 = np.random.permutation(img_batch)[:2]
    img1, img2 = batch_imgs.filename.sample(n=2)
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
    fig.canvas.mpl_connect('key_press_event', on_key_press)
    fig.canvas.mpl_connect('key_release_event', on_key_release)
    return fig, axes

def expected_score(rating1, rating2):
    return (1 / (1 + 10 ** ((rating2 - rating1) / 400)))

def update_scores(winner, loser, ratings, k=32):
    ''' core function to update the ratings after each comparisson '''
    rating_winner = ratings[ratings.filename==winner].iloc[0].rating
    rating_loser = ratings[ratings.filename==loser].iloc[0].rating
    expected_winner = expected_score(rating_winner, rating_loser)
    expected_loser = expected_score(rating_loser, rating_winner)
    ratings.loc[ratings.filename==winner, 'rating'] = (rating_winner + k * (1 - expected_winner))
    ratings.loc[ratings.filename==loser, 'rating'] = (rating_loser + k * (0 - expected_loser))
    return ratings

global release_times 
release_times ={}
def on_key_press(event: KeyEvent, repeat_threshold=0.05):
    global keypressed # TODO this needs to be reworked -- this time delay is too inconsistent and gives too many false positives
    keypressed = event.key
    current_time = time.time()
    last_release = release_times.get(keypressed, 0)
    if (current_time - last_release) < repeat_threshold: 
        return
    global real_keypress 
    real_keypress = True

def on_key_release(event: KeyEvent):
    key = event.key # TODO this doesn't work unfortunately -- if you hold a key, the OS spams press & release
    release_times[key] = time.time()

@lru_cache(maxsize=64)
def load_image(im_path):
    img = Image.open(im_path)
    return ImageOps.exif_transpose(img)

def update_images(fig, axes, image1, image2, ratings, target_path, i, update_strength, 
                  text_color='k', face_color='k'): # TODO i needs to be reworked -- the whole flow of this function is hacky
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
    fig.waitforbuttonpress()

    if not real_keypress: # TODO this is broken -- need to figure out a way to tell the difference between a stuck key and a single press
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
        ratings.loc[ratings.filename==image1].rating =0
        os.remove(image1_path)
        return image1
    elif keypressed == '.':
        print(f'removing {image2=}')
        ratings = update_scores(image1, image2, ratings, k=update_strength)
        ratings.loc[ratings.filename==image2].rating =0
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
    global keypressed, last_press_time
    keypressed, last_press_time = '', {}
    checked_hash = [] # hash representing image pairs that have already been checked
    deleted = []
    target_path = './test_images'
    fname_ratings = 'ratings.csv'
    centres_w_amp = [[1030,29], [970, 29]]
    image_list, ratings = init_img_ratings(target_path, centres_w_amp, fname_ratings)
    ratings_path = os.path.join(target_path, fname_ratings)
    print(f'{ratings.shape=}')
    atexit.register(save_updated_ratings, ratings, ratings_path)
    # score_windows = [define_score_window(*score_window) for score_window in centres_w_amp]
    rounds=5
    pairs_per_round = 55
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

