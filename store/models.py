from django.db import models


class Product(models.Model):
    CATEGORY_CHOICES = [
        ('Originals', 'Originals'),
        ('Accesorios', 'Accesorios'),
        ('Chamarras', 'Chamarras'),
        ('Fútbol', 'Fútbol'),
    ]

    name = models.CharField(max_length=120)
    category = models.CharField(max_length=40, choices=CATEGORY_CHOICES)
    price = models.DecimalField(max_digits=8, decimal_places=2)
    description = models.TextField()
    image_url = models.URLField()
    featured = models.BooleanField(default=True)

    def __str__(self):
        return self.name


class NewsletterSubscriber(models.Model):
    email = models.EmailField(unique=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.email