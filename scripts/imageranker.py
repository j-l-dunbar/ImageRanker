from utils_imageranker import *

def score_batches_images(args):
    ''' get `batch_size` images from `ratings` and compares them in pairs
        waits for user input to select a winner '''
    for key,value in args.items():
        print(f"\t{key:>20}: {value}")
    fig, axes, ratings, target_path, update_strength, centres_w_amp, batch_size, pairs_per_round, rounds = setup_ratings_df(**args)
    for round in range(1,rounds+1):    
        batch_imgs = make_image_batch(ratings, centres_w_amp, group_size=batch_size)
        checked_hash = set()
        pairs_checked = 0
        max_times_checked = 20*pairs_per_round
        for check_counter in range(max_times_checked):
            img1, img2 = choose_img_pair(batch_imgs)
            hashed = gen_pair_hash(img1, img2)
            if hashed not in checked_hash:
                pairs_checked+=1
                checked_hash.add(hashed)
                update_images(fig, axes, img1, img2, ratings, target_path, i=0, update_strength=update_strength)
            if pairs_checked>=pairs_per_round:
                break
            if check_counter==max_times_checked:
                print("Couldn't find enough valid pairs")
        print(f'Finished Round {round}')
    fig.close()
    return ratings

if __name__=='__main__':
    default_args = {    
                'target_path' : os.path.curdir,
                'centres_w_amp' : None,
                'update_strength' : 64,
                'batch_size' : 70,
                'pairs_per_round' : None,
                'rounds' : 15,
                'fullscreen' : True,
    }
    args = arg_parser(**default_args) # args can be overwritten by argparser
    score_batches_images(args)
