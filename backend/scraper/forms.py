from django import forms
from questions.models import Question, Category

class QuestionForm(forms.ModelForm):
    class Meta:
        model = Question
        fields = ['question_text', 'answer', 'difficulty', 'domain', 'tags', 'source_website']
        widgets = {
            'question_text': forms.Textarea(attrs={
                'class': 'w-full bg-slate-800 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors',
                'rows': 4,
                'placeholder': 'Enter the question here...'
            }),
            'answer': forms.Textarea(attrs={
                'class': 'w-full bg-slate-800 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors',
                'rows': 6,
                'placeholder': 'Enter the detailed answer/explanation (Markdown supported)...'
            }),
            'difficulty': forms.Select(attrs={
                'class': 'w-full bg-slate-800 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors'
            }),
            'domain': forms.Select(attrs={
                'class': 'w-full bg-slate-800 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors'
            }),
            'tags': forms.TextInput(attrs={
                'class': 'w-full bg-slate-800 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors',
                'placeholder': 'e.g. loops,oop,recursion (comma separated)'
            }),
            'source_website': forms.TextInput(attrs={
                'class': 'w-full bg-slate-800 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors',
                'placeholder': 'e.g. GeeksforGeeks, Manual Entry'
            }),
        }

class CategoryForm(forms.ModelForm):
    class Meta:
        model = Category
        fields = ['name', 'description']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'w-full bg-slate-800 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors',
                'placeholder': 'Category name (e.g. Operating Systems)'
            }),
            'description': forms.Textarea(attrs={
                'class': 'w-full bg-slate-800 border border-slate-700 rounded-lg p-3 text-white focus:outline-none focus:border-indigo-500 transition-colors',
                'rows': 3,
                'placeholder': 'Brief description of the domain...'
            }),
        }
