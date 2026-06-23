import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import time
import argparse
import json
import atexit
import os
from functools import lru_cache
from PIL import Image, ImageOps
from matplotlib.backend_bases import KeyEvent


class ImageRankerApp():
    def __init__(self, target_path, update_strength, fullscreen, windows_amp, fname_ratings='ratings.csv', **args):
        self.release_times = {}
        self.keypressed = None
        self.real_keypress = False
        self.target_path = target_path
        self.update_strength = update_strength
        self.windows_amp = windows_amp
        # self.batch_size = batch_size
        # self.pairs_per_round = pairs_per_round
        # self.rounds = rounds
        self.fullscreen = fullscreen
        self.fname_ratings = fname_ratings
        self.ratings_path = os.path.join(target_path, fname_ratings)
        
        

    def setup_ratings_df(self):
        ''' read the ratings data, make the df, init the plots, return the relevant variables for processing '''
        self.ratings = self.init_img_ratings(self.target_path, self.windows_amp, self.fname_ratings)
        self.ratings_path = os.path.join(self.target_path, self.fname_ratings)
        atexit.register(self.save_updated_ratings)
        self.fig, self.axes = self.setup_plots() 
        return self.fig, self.axes, self.ratings 

    def init_img_ratings(self, target_path, windows_amp, 
                        fname_ratings='ratings.csv', 
                        fname_alt_ratings='alt_ratings.csv', 
                        default_score=1000, ):
        ''' reads in valid image files from the target path
        sets up a ratings file to record the scores '''
        image_list = self.check_for_imgs(target_path)
        ratings_path = os.path.join(target_path, fname_ratings)
        alt_ratings_path = os.path.join(target_path,fname_alt_ratings)
        columns = ['filename', 'rating']
        default_frame = pd.DataFrame(columns=columns)
        self.ratings = self.get_ratings_file(ratings_path, 
                                default_ratings=default_frame)
        self.alt_ratings = self.get_ratings_file(alt_ratings_path, 
                                    default_ratings=default_frame)
        self.ratings, count = self.populate_missing_imgs(image_list, self.ratings, self.alt_ratings, default_score)
        self.save_updated_ratings()
        if any(self.ratings.rating!=default_score):
            self.show_score_hist(self.ratings, windows_amp)
        return self.ratings

    def setup_plots(self, vertical=False, face_color='k'):
        ''' initializes the figure to be used to rank the images '''
        fig, axes = plt.subplots(ncols=2, nrows=1, figsize=(20, 10))    
        if vertical: fig, axes = plt.subplots(ncols=1, nrows=2, figsize=(19, 23))    
        fig.patch.set_facecolor(face_color) 
        plt.subplots_adjust(left=0.05, bottom=0.05, right=0.95, 
                            top=0.95, wspace=0.05, hspace=0.05)
        if self.fullscreen:
            mng = plt.get_current_fig_manager()
            mng.full_screen_toggle()
        plt.rcParams['image.cmap'] = 'gray'    
        fig.canvas.mpl_connect('key_press_event', self.on_key_press)
        fig.canvas.mpl_connect('key_release_event', self.on_key_release)
        return fig, axes

    def save_updated_ratings(self):
        self.ratings.to_csv(self.ratings_path, columns=['filename', 'rating'], index=False)

    def on_key_press(self, event: KeyEvent, key_press_interval=0.05):
        ''' records when and which key is pressed '''
        self.keypressed = event.key
        current_time = time.time()
        last_release = self.release_times.get(self.keypressed, 0)
        if (current_time - last_release) < key_press_interval: 
            # two presses happend too close together 
            return
        self.real_keypress = True
    
    def on_key_release(self, event: KeyEvent):
        ''' debouncing the key press if held down '''
        key = event.key 
        self.release_times[key] = time.time()



    def update_images(self, image1, image2, text_color='k', face_color='k'):
        ''' shows two images, and accepts user prompt for winner '''
        ax1, ax2 = self.axes
        fig = self.fig
        # clear the old images
        ax1.cla()
        ax2.cla()
        # load the new images
        image1_path = os.path.join(self.target_path, image1)
        image2_path = os.path.join(self.target_path, image2)
        self.fig.patch.set_facecolor(face_color) 
        try:
            image1_data = self.load_images_wrap(image1_path)
            ax1.imshow(image1_data)
        except Exception:
            print(f'could not display image {image1=}...')
            return False
        try:
            image2_data = self.load_images_wrap(image2_path)
            ax2.imshow(image2_data)
        except Exception:
            print(f'could not display image {image2=}...')
            return False
        ax1.set_title(f"{image1[:21]}", c=text_color)
        ax2.set_title(f"{image2[:21]}", c=text_color)
        fig.canvas.draw()
        fig.show()

        # Wait for user input
        self.real_keypress = False
        fig.waitforbuttonpress()

        if not self.real_keypress: 
            raise Exception('Key press interval was too short')
        # score pair
        if self.keypressed in ["left", 'j', 'd', '-', '1']: 
            self.ratings = self.update_scores(image1, image2, self.ratings, k=self.update_strength)
            return True
        elif self.keypressed in ["right", 'k', 'f', '=', '2']:
            self.ratings = self.update_scores(image2, image1, self.ratings, k=self.update_strength)
            return True
        # delete selected image
        elif self.keypressed == ',':
            print(f'removing {image1=}')
            self.ratings = self.update_scores(image2, image1, self.ratings, k=self.update_strength)
            self.ratings.loc[self.ratings.filename==image1, 'rating']=0
            os.remove(image1_path)
            return True
        elif self.keypressed == '.':
            print(f'removing {image2=}')
            self.ratings = self.update_scores(image1, image2, self.ratings, k=self.update_strength)
            self.ratings.loc[self.ratings.filename==image2, 'rating']=0
            os.remove(image2_path)
            return True
        # skip scoring pair
        elif self.keypressed in ['up', 'backspace', '`']:
            print(f"\t{image1, image2}")
            return False 
        # exit program
        else:
            exit()
    
    ### Setup Dataframe
    def check_for_imgs(self, target_path, valid_img_types=None):
        ''' find all the valid images in the target path '''
        if valid_img_types is None: 
            valid_img_types = ['.jpeg', '.jpg', '.png', '.webp']
        imgs_in_target=[]
        for root, dirs, files in os.walk(target_path):
            for name in files:
                if os.path.splitext(name)[-1] in valid_img_types:
                    imgs_in_target.append(name)
        return imgs_in_target

    def get_ratings_file(self, ratings_path, default_ratings): 
        ratings = default_ratings
        if not os.path.exists(ratings_path):
            fname = os.path.basename(ratings_path)
            if fname=='ratings.csv': 
                print('No Ratings Defined')
                print(f'Should a {fname} file be made? y/[n]: ', end='')
                if input().lower() not in ['y', 'yes']:
                    exit()
                print()
        else: 
            with open(ratings_path) as f: 
                ratings = pd.read_csv(f)
        return ratings

    def populate_missing_imgs(self, image_list, ratings, alt_ratings, default_score=1000):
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

    def read_csv_df(self, ratings_path, df_ratings=None):
        ''' read in the ratings file as a csv to a pandas dataframe '''            
        if os.path.exists(ratings_path):
            with open(ratings_path) as f: 
                df_ratings = pd.read_csv(f)
        else:       
            print('No Ratings Defined')
        return df_ratings

    def show_score_hist(self, df_ratings, windows_amp, bins=150):
        ''' show a historgram of all the ratings in the ratings.csv file '''
        df_ratings = df_ratings[df_ratings.rating !=0]
        df_no_1000 = df_ratings[df_ratings.rating !=1000.0]
        print(f'num unscored: {df_ratings.shape[0]-df_no_1000.shape[0]}')
        fig_score_hist = plt.hist(df_no_1000.rating, bins)
        if windows_amp:
            for i, [centre, ampli] in enumerate(windows_amp):
                in_range = df_ratings[df_ratings.rating.between(centre-ampli, centre+ampli)].shape[0]
                print(f'{centre-ampli, centre+ampli}:{in_range}')
                plt.text(x=centre, y=0, s=in_range, size=10,
                        horizontalalignment='center', 
                        verticalalignment='bottom')
                plt.axvline(x=centre, c='r', alpha=0.2)
                plt.axvline(x=centre+ampli, c='g', alpha=0.2)
                plt.axvline(x=centre-ampli, c='g', alpha=0.2)     
        plt.show()
        return fig_score_hist

    def update_scores(self, winner, loser, ratings, k=32):
        ''' core function to update the ratings after each comparisson '''
        rating_winner = ratings[ratings.filename==winner].iloc[0].rating
        rating_loser = ratings[ratings.filename==loser].iloc[0].rating
        expected_winner = self.expected_score(rating_winner, rating_loser)
        expected_loser = self.expected_score(rating_loser, rating_winner)
        ratings.loc[ratings.filename==winner, 'rating'] = (rating_winner + k * (1 - expected_winner))
        ratings.loc[ratings.filename==loser, 'rating'] = (rating_loser + k * (0 - expected_loser))
        return ratings

    def expected_score(self, rating1, rating2):
        ''' Elo score adjustment '''
        return (1 / (1 + 10 ** ((rating2 - rating1) / 400)))

    def load_images_wrap(self, im_path, max_size=(1920,1080)):
        return load_image(im_path, max_size)

@lru_cache(maxsize=64)
def load_image(im_path, max_size=(1920,1080)):
    ''' loads images, keeps them cached for reuse '''
    img = Image.open(im_path)
    img = ImageOps.exif_transpose(img)
    img.thumbnail(max_size, Image.LANCZOS)
    return img


### accept command line arguments
def arg_parser(target_path, windows_amp, update_strength, batch_size, pairs_per_round, rounds, fullscreen):
    ''' Accepts commandline arguments '''
    parser = argparse.ArgumentParser(
        description='Rank images within a folder using an Elo score via tournament'
    )
    parser.add_argument('-p', '--path',
                        nargs='?',
                        default=target_path,
                        type=str,
                        help='the directory containing the images to be scored'
                        )    
    parser.add_argument('-w', '--windows_amp',
                        nargs='?',
                        default=windows_amp,
                        type=json.loads,
                        help='list of lists containing a centre (Elo score) and an amplitude (range) within witch images will be chosen to compare'
                        )
    parser.add_argument('-u', '--update_strength',
                        nargs='?',
                        default=update_strength,
                        type=int,
                        help='the max amount a score will change in a single comparison'
                        )
    parser.add_argument('-s', '--batch_size',
                        nargs='?',
                        default=batch_size,
                        type=int,
                        help='how many images will be compared at a time'
                        )
    parser.add_argument('-n', '--n_pairs_checked',
                        nargs='?',
                        default=pairs_per_round,
                        type=int,
                        help='how many times two images will be sampled from a given batch. Defaults to batch_size'
                        )
    parser.add_argument('-r', '--rounds',
                        nargs='?',
                        default=rounds,
                        type=int,
                        help='how many batches will be chosen before the program exits'
                        )
    parser.add_argument('-f', '--fullscreen',
                        nargs='?',
                        default=fullscreen,
                        type=bool,
                        help='if the figure will open in fullscreen or not'
                        )
    parser.add_argument('-v', '--verbose',
                        nargs='?',
                        default=True,
                        type=bool,
                        help='if the values will be displayed before the program runs'
                        )    
    args = parser.parse_args()
    script_args = {    'target_path' : args.path,
                'windows_amp' : args.windows_amp,
                'update_strength' : args.update_strength,
                'batch_size' : args.batch_size,
                'pairs_per_round' : args.n_pairs_checked if args.n_pairs_checked else args.batch_size,
                'rounds' : args.rounds ,
                'fullscreen' : args.fullscreen,
    }
    if args.verbose: display_args(script_args)
    return script_args

def display_args(args_dict):
    ''' display the arguments to be fed into the script '''
    print(f"\t{'Name':>20}   {'Value'}")
    print(f"\t{10*'-':>20}   {10*'-'}")
    for key,value in args_dict.items():
        print(f"\t{key:>20} : {value}")


### Select a batch of images
def define_score_window(centre, amplitude):
    ''' converts a centre and amplitue into an equivalent min-max range '''
    max_score = centre + amplitude
    min_score = centre - amplitude
    return [min_score, max_score]

def slice_valid_imgs(ratings, score_windows):
    ''' find all images that are within the valid score window '''
    if score_windows is None: 
        return ratings
    masks = [ratings.rating.between(lo, hi) for (lo, hi) in score_windows]
    return ratings[pd.concat(masks, axis=1).any(axis=1)]

def select_batch(valid_images, group_size):
    ''' select a subset of all the valid images to be compared to each other as a batch '''
    if valid_images.shape[0]<=group_size:
        return valid_images
    return valid_images.sample(n=group_size)

def make_image_batch(ratings, windows_amp, batch_size=100, retries=15, **args):
    ''' takes a ratings file and some ratings windows from which to sample
        returns a slice of the df according to group_size 
        the sample windows will group upto `retrys` times if too few targets found
    '''
    score_windows = [define_score_window(cent, amp) for [cent, amp] in windows_amp] if windows_amp else None
    valid_images = slice_valid_imgs(ratings, score_windows)
    batch_imgs = select_batch(valid_images, batch_size)
    if len(batch_imgs)<batch_size and retries>0: 
        print(f"Insufficient images in {score_windows}...")
        # expand the target areas
        windows_amp = [(cent, (amp+1)*1.25) for [cent, amp] in windows_amp]
        batch_imgs = make_image_batch(ratings, windows_amp, batch_size, retries-1)
    return batch_imgs



### Score Pairs Within Batch Images
def choose_img_pair(batch_imgs):
    ''' choose 2 images to be compared, that haven't yet beeen compared '''
    img1, img2 = batch_imgs.filename.sample(n=2)
    return img1, img2

def gen_pair_hash(img1, img2):
    ''' Adds the hash of the two images being compared to the hash table'''
    hashed_pair = frozenset((img1, img2))
    return hashed_pair




