from imageranker_utils import *
deleted = []
target_path = './test_images'
centres_w_amp = [[1000,16], [1100, 32]]
image_list, ratings = init_img_ratings(target_path, centres_w_amp, fname_ratings='ratings.csv')
# score_windows = [define_score_window(*score_window) for score_window in centres_w_amp]
batch_imgs = make_image_batch(ratings, centres_w_amp, group_size=20)

fig, axes = setup_plots()
checked_hash = []
pairs_per_round = 5
pairs_checked = 0
for _ in range(100):
    img1, img2 = choose_img_pair(batch_imgs)
    hashed = gen_pair_hash(img1, img2)
    if not hashed in checked_hash: 
        pairs_checked+=1
        checked_hash.append(hashed)
        update_images(fig, axes, img1, img2, ratings, target_path, i=0, update_strength=64)
    if pairs_checked>=pairs_per_round:
        break

