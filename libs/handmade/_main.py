#made by sand
from time import sleep,monotonic,time
from libs.progress.bar import Bar
from math import floor,ceil
from time import sleep,strftime
from os import listdir
from os import name as sysname
from os.path import isfile
from .utils import *
from .ffiles import *
from .terminal import *
from libs.readchar import key
import vlc as vlc
import threading
import random
import platform
import os

@export
def init_main(self):
    #process arg passed with the start command


    #check problem with windows
    self.sysname = sysname

    if sysname == 'nt':
        self.separator = '\\'

    else:
        self.separator = '/'


    self.exterior = self.exterior_song.rsplit(self.separator , 1)[0]

    if self.exterior:
        self.separator += self.separator

    vlc_arg= [
        "--audio-replay-gain-mode=track",
        "--audio-replay-gain-preamp=0",
        "--audio-replay-gain-default=0"
        "--audio-replay-gain-peak-protection",
    ]

    self.sys_architecture = platform.machine()
    self.stay = True  # False pour quiter le lecteur
    self.pause = 0  # pour mettre en pause le lecteur+la barre
    self.bar = None   # la barre de progression du temps de la chanson
    self.search = False   # pour mettre en pause l afichhage le temps de finir une recherche


    os.environ["VLC_VERBOSE"] = str("-1") # retire les message de warning vlc cassant l affichage
    self.instance = vlc.Instance( *vlc_arg )

    if self.instance is None:
        raise RuntimeError(f"VLC failed to initialize with options: {vlc_arg}")
    self.player = self.instance.media_player_new()  # lecteur


    self.played = []  # historique
    self.to_play = []
    self.timer = None
    self.words = None # parole si existante
    self.input = ReadChar() # systeme d'input
    self.debug_input = []
    self.asker.debug_input = self.debug_input


    try:
        from ChimkenMPRIS import MPRIS_server
        self.MPRIS = MPRIS_server()
    except:
        self.MPRIS = False



    self.logger["main"].debug(f" user on { self.sysname } { self.sys_architecture }  ")


@export
def main( self ):
    """
    cette fonction est la fonction d'initialisation du programme et de fonctionnement
    """


    self.get_param()#get param from file if it exists else create it


    self.connect_to_discord()


    self.launch_mpris()

    self.logger["image"].info("loading imgs")
    self.get_img( self.path_to_img,start = 1 )#scan all image in repertory
    self.check_adress()#see if current file adress exist

    self.load_songs()#try to load the song
    self.load_script()#WIP


    if len( self.files) == 0:
        while len( self.files ) == 0:# if folder is empty
            self.logger["main"].warning( "music folder is empty" )
            self.out( "no song in folder" )
            self.change_main_path()
            self.load_songs()

    if self.sound_manager != "base":#base sound manager need a media playing to get volume
        self.start_sound()
        self.display()

    if self.exterior: # if an argument was pasted from command line
        if self.exterior_song:
            print(self.exterior_song)
            self.exterior_song = clear_adjacent( self.exterior_song, [ "/" ], 2 )
            self.exterior_song = "//".join( self.exterior_song.rsplit( "/", 1 ) )
            self.logger["main"].info("loading song from command line")
            print(self.exterior_song)
            #self.update_song_database( [ self.exterior_song ] )
            self.song = self.Song(self.get_index_data( [ self.exterior_song ] )[ 0 ], self.exterior_song ,self.separator )
            self.logger["main"].debug(f"loaded {self.song}")
            self.play_song(0)

    else:
        if self.playlist: #load playlist if there's one
            self.load_playlist()

        if self.last_song and self.auto_last_song: #launch last played sont if configured to

            #f isfile(self.last_song[1]) and self.path_to_file in self.last_song[1]
            if isfile(self.last_song[1]) :
                self.logger["main"].info("loading last played song")
                self.last_song[ 0 ] = int( self.last_song[ 0 ] )

                self.song = self.Song( self.last_song[0] , self.last_song[1], self.separator )
                self.play_song(0)



    while self.stay:
        self.get_input()#interface

    self.end()

@export
def n_input(self):
    """
    cette fonction permet de garder une méme ligne pour l'input
    """
    lup()
    wipe_line()

@export
def display( self , space = False ):
    """
    cette fonction affiche l'image ,recupére la durée de la chanson ainsi que le nom de la chanson en cours,
    le volume de la musique ainsi que creer la bar de progression si besoin

    limite:
    il est nécessaire qu'une chanson soit selectionné
    """
    self.logger["main"].trace("called display update")

    if space:
        self.changed.append("space")

    if self.song:
        if not "display" in self.changed:
            self.changed.append("display")# previens l'affichage d'un changement
        if not "bar" in self.changed:
            self.changed.append("bar")
        if self.word and self.words != [] and self.last_word != -1:
            if not "word" in self.changed:
                self.changed.append("word") #previens l"affichage d'un changement




@export
def get_input( self ):
    """
    cette fonction est le menu principal qui permet a l'utilisateur d'interagir avec le programme
    """
    got = ninput( self.update_logic, error = False, text = "" , before = ":",condition = self.is_finished , escape = None , Ufonc = self.update_display, debug_input = self.debug_input )
    lup()# permet d'eviter de recharger l ecran a chaque input en conservant la ligne
    wipe_line()

    self.logger["main"].info(f"user input : {got}")
    if got == None:
        self.stay = False
        return

    if all_numbers( got, len( self.files ), 1 ):#chanson selectionné
            self.find_song_database( int( got ) )
            self.next_song = None
            self.play_song( 0 )

    if self.search:#recherche terminé
        self.display()
        self.search = False

    if not got and self.song:#pause
        self.wind( 6 )

    x = 0
    stop = False
    while x < len( self.commands) and not stop:#executer la première commande contenu dans la chaine donné par l utilisateur
        if   self.commands[ ( index := self.command_pos[ x ] ) ][0] in got:#prenant en compte les modification de l'utilisateur et eviter que les plus petite command shadow les plus grande
            self.commands[ index ][1]( *self.commands[ index ][2] )#lancer la function souhaité

            stop = True

        x+=1

@export
def load_all( self ):
    """
    cette fonction permet de recharger toute les images ainsi que toute les chanson et
    remmetre a 0 le lecteur en passant
    """
    self.logger["main"].info("reloading all")
    self.player.stop()
    self.load_songs()
    self.get_img( self.path_to_img, start = 1 ) #charge toute les image en memoire
    self.write_param()

@export
def wind( self, mode, pause = False  ):
    """
    cette fonction permet de:
    avancer de 10 seconde : mode 1
    reculer de 10 seconde : mode 2
    augmenter le volume de 10% : mode 3
    baisser le volume de 10% : mode 4
    couper/reactiver le son : mode 5
    mettre la musique en pause : mode 6
    afficher/cacher les image : mode 7
    jouer la chanson en boucle : mode 8
    de jouer en aleatoire/dans l'ordre : mode 9
    et actualise l'affichage a chaque fois

    limite:
    le volume du son est compris entre 0 et 100%
    """
    if mode == 1: # avance de 10 seconde
        if  self.bar:
            self.player.set_time( min( self.player.get_length() - 1000, self.player.get_time() + 10000 ) )
            self.logger["main"].info("fowarded 10 sec")
            self.changed.append("bar")

    if mode == 2:# recule de 10 seconde
        if self.bar:
            self.player.set_time( max( 0, self.player.get_time() - 10000 ) )
            self.bar.index -= 10
            self.logger["main"].info("rewinded 10s")
            self.changed.append("bar")

    if mode == 3: # augmente le volume de 5
        self.volume = min( 100, self.volume + 5 )
        self.set_volume()

        if not "volume" in self.changed: #si l'affichage n'a pas deja ete prevenu
            self.changed.append("volume")#previens l'affichage que le volume a changer

        self.logger["main"].info("up volume by 5")
        self.logger["main"].debug("f new volume: {self.volume}")
        sleep(0.001)


    if mode == 4:# baisse le volume de 5
        self.volume = max( 0, self.volume - 5 )
        self.set_volume()
        sleep(0.02)

        if not "volume" in self.changed:#si l'affichage n'a pas deja ete prevenu
            self.changed.append("volume")#previens l'affichage que le volume a changer

        self.logger["main"].info("down volume by 5")
        self.logger["main"].debug("f new volume: {self.volume}")




    if mode == 5:# mute the music
        self.deafen()

    if mode == 6:# play / pause the music

        if self.pause:
            self._unpause()

        else:
            self._pause()

    if mode == 7:# quit the player
        self.stay = False

    if mode == 15:# go back to music start
        self.logger["main"].info("rewind song to the start")
        self.player.set_time( 0 )
        self.bar.index = 0
        self.changed.append("bar")


# use self.wind(6) instead : play/pause
@export
def _pause( self ):

    self.pause = True
    self.player.pause()
    self.logger["main"].debug(f" pause state : True")

    self.send_to_dbus("playback_status","Paused")

    if self.song and self.discord and self.discordRP:
         self.pause_discord_status()


# use self.wind(6) instead : play/pause
@export
def _unpause( self ):

    self.pause = False
    self.player.pause()
    self.logger["main"].debug(f" pause state : False")

    self.send_to_dbus("playback_status","Playing")

    if self.song and self.discord and self.discordRP:
        self.update_discord_status()





@export
def set_timer( self ):
    """
    cette fonction permet de demander a l'utilisateur un temps avant l'arrêt en minute
    """
    end_menu = [ "quit", "mute", "pause" ]
    word = self.asker.menu_deroulant( end_menu ,self.update_logic)

    update_menu = [ "time", "song", "time-song"]
    update_count = [ "minute" , "songs" ,"minute and wait till end of the song"]
    display = ["mins","songs","mins+"]
    update = self.asker.menu_deroulant( update_menu ,self.update_logic)
    if  word < 3 and update < 3:
        #self.timer_mode = word

        self.out( "enter nothing to delete current timer" )
        choice = self.ask( f"shutdown in  x  {update_count[update]} :" )

        if all_numbers( choice ):
            self.timer = { "elapsed": 1 , "remaining" : int( choice ) , "start" : monotonic() , "end_mode": end_menu[  word ] , "update_mode" : update_menu[ update ], "display": display[update] }
            self.logger["main"].info("set timer")
            self.logger["main"].debug(f"timer : {self.timer}")
        else:
            self.timer = None

    else:
         self.timer = None

    self.display()

@export
def end_timer(self):
    self.logger["main"].debug(f"called end of timer : {self.timer}")
    if self.timer["end_mode"] == "quit":
        self.end()

    elif self.timer["end_mode"] == "mute":
        self.wind(5)

    elif self.timer["end_mode"] == "pause":
        sleep(0.1)
        self.wind(6)

    self.timer = None

@export
def param_center( self ):
    """
    cette fonction permet de gérer les différents paramétre boolean
    """
    word = 0
    white()
    #tooltip , name , type
    param = [ [x[ 1 ],x[ 0 ],x[ 3 ] ]  for x in self.params if x[ 4 ] ]

    while word < len( param ) :
        tooltip = [ [ x[ 0 ], getattr( self, x[ 1 ] ) ] for x in param ]

        word = self.asker.menu_deroulant( [ f"{x[0]} : {bool(x[1])}" for x in tooltip ] ,self.update_logic, cursor = word, search = True)
        lup()
        out( " " * ( len( tooltip ) + 3 ) )
        ldown()


        if word < len( tooltip ):
                setattr(self,param[  word  ][ 1 ], 1 - tooltip[  word  ][ 1 ] ) # if choice is a param , edit it
                self.logger["main"].info(f"modified {param[word][1]} to {1 - tooltip[word][1]}")

    self.display()

@export
def manager_manager(self):
    pass

@export
def reset_settings(self):
    """
    cette fonction permet a l'utilisateur de supprimer ses paramétre apres une CONFIRMATION
    """
    a = self.ask(" are you sure you want to reset your setting ? (o/n)")
    if a == "o" or a == "1" or a == "y":
        self.reset()

@export
def clear_cache(self):
    """
    cette fonction permet de suprimer les fichier temporaire (thumbnail , fichier généré a partir de midi...)
    """
    for f in listdir( "appdata/cache" ):
        self.logger["main"].info("cleared cache")
        rm_file( "appdata/cache/" + f )

    self.display()
