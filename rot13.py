from random import randint
from os import system,name

c={'a':'n','b':'o','c':'p','d':'q','e':'r','f':'s','g':'t','h':'u','i':'v','j':'w','k':'x','l':'y','m':'z','n':'a','o':'b','p':'c','q':'d','r':'e','s':'f','t':'g','u':'h','v':'i','w':'j','x':'k','y':'l','z':'m'}

def manuale():
  for x in "abcdefghijklm":
    print( str(x).upper() + " " + str(c[x]).upper(), end="  ")
  print()

def main():
 while True:
  system("cls" if name == "nt" else "clear")
  manuale()
  print()
  l=chr(randint(97,122))
  print(l.upper(),end="")
  i=input(" ")
  i=i.lower()
  if(i==c[l]):
   print("\nRIGHT!",end="")
  else:
   print("\nWRONG!",end="")
  input(" ")
main()
