from utils_imageranker import *

def score_batches_images(rounds, pairs_per_round, **args):
    ''' get `batch_size` images from `ratings` and compares them in pairs
        waits for user input to select a winner '''
    ira = ImageRankerApp(**args)
    ira.setup_ratings_df()

    checked_hash = set()
    for check_pairs_round in range(1,rounds+1):    
        batch_imgs = make_image_batch(ira.ratings, **args)
        pairs_checked = 0
        max_times_checked = 20*pairs_per_round
        for check_counter in range(max_times_checked):
            img1, img2 = choose_img_pair(batch_imgs)
            hashed = gen_pair_hash(img1, img2)
            if hashed not in checked_hash:
                checked_hash.add(hashed)
                checked_result = ira.update_images(img1, img2)
                if type(checked_result)==str:  # remove deleted image from the batch
                    row = batch_imgs.loc[batch_imgs.filename==checked_result].index
                    batch_imgs.drop(row, inplace=True)
                if checked_result==True: 
                    pairs_checked+=1
            if pairs_checked>=pairs_per_round:
                break
            if check_counter==max_times_checked:
                print("Couldn't find enough valid pairs")
        # print(f'{check_pairs_round}', end=' ')

if __name__=='__main__':
    default_args = {    
                'target_path' : os.path.curdir,
                'windows_amp' : None,
                'update_strength' : 64,
                'batch_size' : 30,
                'pairs_per_round' : None,
                'rounds' : 150,
                'fullscreen' : True,
    }
    args = arg_parser(**default_args) # args can be overwritten by argparser
    score_batches_images(**args)
