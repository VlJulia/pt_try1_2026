from django import forms


class LoginForm(forms.Form):
    username = forms.EmailField(
        required=True,
        widget=forms.EmailInput(attrs={
            'placeholder': 'user@company.com',
            'class': 'form-input'
        }),
        label="Email"
    )

    password = forms.CharField(
        required=True,
        widget=forms.PasswordInput(attrs={
            'placeholder': 'Введите пароль',
            'class': 'form-input'
        }),
        label="Пароль"
    )