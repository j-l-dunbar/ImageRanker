from imageranker_utils import *

def main():
    args = arg_parser()
    target_path, update_strength, centres_w_amp, batch_size, pairs_per_round, rounds, fullscreen = args
    checked_hash = [] # hash representing image pairs that have already been checked
    # deleted = []
    fname_ratings = 'ratings.csv'
    image_list, ratings = init_img_ratings(target_path, centres_w_amp, fname_ratings)
    ratings_path = os.path.join(target_path, fname_ratings)
    atexit.register(save_updated_ratings, ratings, ratings_path)
    fig, axes = setup_plots(fullscreen=fullscreen) 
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

        
if __name__=='__main__':
    main()
