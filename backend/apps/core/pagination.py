from rest_framework.pagination import PageNumberPagination


class StandardPagination(PageNumberPagination):
    """50 baris per halaman; klien boleh meminta ?page_size= sampai 500 (mis. daftar pengguna untuk dropdown)."""

    page_size = 50
    page_size_query_param = "page_size"
    max_page_size = 500
