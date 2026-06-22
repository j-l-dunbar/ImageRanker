from imageranker_utils import *
import argparse


def main():
    parser = argparse.ArgumentParser(
        description='Rank images within a folder using an Elo score via tournament'
    )
    parser.add_argument('-s',
                        '--strength',
                        nargs='?',
                        const=32,
                        type=int,
                        help='the mean amount a score will change in a single comparison'
                        )
    parser.add_argument('-s',
                        '--strength',
                        nargs='?',
                        const=32,
                        type=int,
                        help='the mean amount a score will change in a single comparison'
                        )
    args = parser.parse_args()
    update_strength = args.strength*2

    checked_hash = [] # hash representing image pairs that have already been checked
    deleted = []
    target_path = os.curdir #TODO -- needs to be an argument or in a params file
    fname_ratings = 'ratings.csv'
    centres_w_amp = [[1000,9]]#, [970, 29]] #TODO -- needs to be an argument or in a params file
    image_list, ratings = init_img_ratings(target_path, centres_w_amp, fname_ratings)
    ratings_path = os.path.join(target_path, fname_ratings)
    print(f'{ratings.shape=}')
    atexit.register(save_updated_ratings, ratings, ratings_path)
    rounds=115 #TODO -- needs to be an argument or in a params file
    batch_size = 66 #TODO -- needs to be an argument or in a params file
    pairs_per_round = batch_size#(batch_size**2-batch_size)/2
    fig, axes = setup_plots(fullscreen=True) #TODO -- needs to be an argument or in a params file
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
                print("Couln't find enough valid pairs")
        print(f'Finished Round {round}')

        
if __name__=='__main__':
    main()
