from django.utils.cache import add_never_cache_headers


def do_not_keep_pages(get_response):
    """Tell the browser not to keep the pages of somebody who is logged in (FB-36).

    Otherwise the Back button shows the last page again after the log out,
    also to the next person on a shared computer.
    """

    def middleware(request):
        response = get_response(request)
        if request.user.is_authenticated:
            add_never_cache_headers(response)
        return response

    return middleware
