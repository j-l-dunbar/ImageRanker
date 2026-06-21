from imageranker_utils import *
deleted = []
target_path = './test_images'
centres_w_amp = [[1000,16], [1100, 32]]
image_list, ratings = init_img_ratings(target_path, centres_w_amp, fname_ratings='ratings.csv')
score_windows = [define_score_window(*score_window) for score_window in centres_w_amp]
batch_imgs = make_image_batch(ratings, centres_w_amp, group_size=20)
# print(f'{batch_imgs=}')


