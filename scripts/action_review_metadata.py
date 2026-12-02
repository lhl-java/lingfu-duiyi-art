"""Synchronize current review aliases only after a verified human action review."""
from copy import deepcopy

PENDING = {'candidate_pending_user_review', 'candidate_only', 'pending_user_review',
           'pending_user_static_UI_review', 'in_review', 'not_reviewed'}
NESTED_PENDING = {'pending', 'not_confirmed'}


def pending_aliases(data):
    found = []
    for key in ['artAcceptance', 'status', 'acceptanceScope']:
        if isinstance(data.get(key), str) and data[key] in PENDING:
            found.append(key)
    if data.get('userReviewConfirmed') is False:
        found.append('userReviewConfirmed')
    if data.get('userVisualReviewPending') is True:
        found.append('userVisualReviewPending')
    for key in ['userReview', 'userVisualReview']:
        if isinstance(data.get(key), dict) and data[key].get('status') in NESTED_PENDING:
            found.append(key)
    if data.get('userVisualReviewStatus') in NESTED_PENDING:
        found.append('userVisualReviewStatus')
    return found


def synchronize_review_aliases(data, review):
    assert review['status'] == 'confirmed' and review['reviewerType'] == 'human_user'
    assert review['source'] == 'user_message_in_current_chat' and review['scope']
    for key in pending_aliases(data):
        if key in ['artAcceptance', 'status']:
            data[key] = 'accepted_2d_action_art_stage'
        elif key == 'acceptanceScope':
            data[key] = review['scope']
        elif key == 'userReviewConfirmed':
            data[key] = True
        elif key == 'userVisualReviewPending':
            data[key] = False
        elif key == 'userVisualReviewStatus':
            data[key] = 'confirmed'
        else:
            data[key] = deepcopy(review)
    return data
