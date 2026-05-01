from django.db import models

# Create your models here.


@property
def image_url(self):
    try:
        return self.image.url
    except:
        return "/static/fallback.jpg"
