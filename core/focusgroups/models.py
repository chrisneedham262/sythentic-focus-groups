from django.db import models

class Run(models.Model):
    stimulus = models.TextField()
    raw_response = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Run {self.id} @ {self.created_at.strftime('%Y-%m-%d %H:%M')}"

# New AdFocusGroup models
class Persona(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()
    is_active = models.BooleanField(default=True)
    
    def __str__(self):
        return self.name

class AdFocusGroup(models.Model):
    stimulus = models.TextField()
    persona = models.ForeignKey(Persona, on_delete=models.CASCADE)
    
    # Extracted scores for easy querying
    clarity_score = models.IntegerField()
    relevance_score = models.IntegerField()
    motivation_score = models.IntegerField()
    overall_score = models.IntegerField()
    
    # Keep full response for reference
    raw_response = models.JSONField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"AdFocusGroup {self.id} - {self.persona.name} @ {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    @property
    def average_score(self):
        return (self.clarity_score + self.relevance_score + self.motivation_score) / 3
