from django.db import models

# Create your models here.

class Users(models.Model):
    user_id = models.PositiveIntegerField(verbose_name="Foydalanuvchi ID")
    balance = models.PositiveIntegerField(default=0, verbose_name="Balans")
    ref = models.PositiveIntegerField(default=0, verbose_name="Takliflar")
    ref_id = models.PositiveIntegerField(default=0, verbose_name="Taklif qilgan ID")
    created = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqti")
    was_subscribed = models.BooleanField(default=False, verbose_name="Obuna bo'lgan")
    rotations = models.PositiveIntegerField(default=3, verbose_name="Aylanishlar soni")
        
    class Meta:
        verbose_name = 'Foydalanuvchi '
        verbose_name_plural = 'Foydalanuvchilar '
        
    def __str__(self):
        return f"{self.user_id}"



class Gift(models.Model):
    name = models.CharField(max_length=50, verbose_name="Sovg'a nomi")
    created = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqti")
    
    class Meta:
        verbose_name = 'Sovga '
        verbose_name_plural = 'Sovg\'alar '
        
    def __str__(self):
        return self.name
    
class SovgaOlganlar(models.Model):
    user = models.ForeignKey(to=Users, on_delete=models.CASCADE, verbose_name="Foydalanuvchi", related_name="gifts_received")
    gift = models.ForeignKey(to=Gift, on_delete=models.CASCADE, verbose_name="Sovg'a")
    created = models.DateTimeField(auto_now_add=True, verbose_name="Yaratilgan vaqti")

    def save(self, *args, **kwargs):
        summa_str = ''.join(filter(str.isdigit, self.gift.name))
        if summa_str:
            summa = int(summa_str)
            self.user.balance += summa
            self.user.save()
        super().save(*args, **kwargs)

    class Meta:
        verbose_name = 'Sovga olgan '
        verbose_name_plural = 'Sovg\'a olganlar '

    def __str__(self):
        return f"{self.gift.name} - {self.user.user_id}"

