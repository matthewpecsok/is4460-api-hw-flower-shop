from django import forms


class PurchaseForm(forms.Form):
    id = forms.IntegerField(min_value=1, widget=forms.HiddenInput)
    quantity = forms.IntegerField(min_value=1)
