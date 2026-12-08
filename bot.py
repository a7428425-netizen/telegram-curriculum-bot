import os
import json
from pathlib import Path
import telebot
from telebot import types

def load_curriculum():
    return json.loads(Path(__file__).with_name('sample.json').read_text(encoding='utf-8'))

def get_stage(stage_id):
    curr = load_curriculum()
    for s in curr.get('stages', []):
        if s['id'] == stage_id:
            return s
    return None

def get_grade(grade_id):
    curr = load_curriculum()
    for s in curr.get('stages', []):
        for g in s.get('grades', []):
            if g['id'] == grade_id:
                return (g, s)
    return (None, None)

def get_subject(grade_id, subject_id):
    grade, stage = get_grade(grade_id)
    if not grade:
        return (None, None, None)
    for subj in grade.get('subjects', []):
        if subj['id'] == subject_id:
            return (subj, grade, stage)
    return (None, grade, stage)

def get_lesson(grade_id, subject_id, lesson_id):
    subj, grade, stage = get_subject(grade_id, subject_id)
    if not subj:
        return (None, None, None, None)
    for lsn in subj.get('lessons', []):
        if lsn['id'] == lesson_id:
            return (lsn, subj, grade, stage)
    return (None, subj, grade, stage)

def get_stages_keyboard():
    curr = load_curriculum()
    markup = types.InlineKeyboardMarkup(row_width=1)
    for stage in curr.get('stages', []):
        markup.add(types.InlineKeyboardButton(stage['name'], callback_data=f"stg:{stage['id']}"))
    return markup

def get_grades_keyboard(stage_id):
    stage = get_stage(stage_id)
    markup = types.InlineKeyboardMarkup(row_width=2)
    if stage:
        buttons = []
        for grade in stage.get('grades', []):
            buttons.append(types.InlineKeyboardButton(grade['name'], callback_data=f"grd:{grade['id']}"))
        markup.add(*buttons)
    markup.add(types.InlineKeyboardButton('🔙 رجوع لاختيار المرحلة', callback_data='back_to_stages'))
    return markup

def get_subjects_keyboard(grade_id):
    grade, stage = get_grade(grade_id)
    markup = types.InlineKeyboardMarkup(row_width=2)
    if grade:
        buttons = []
        for subj in grade.get('subjects', []):
            if subj.get('status') == 'soon' and (not subj.get('lessons')):
                buttons.append(types.InlineKeyboardButton(subj['name'], callback_data=f"coming_soon:{subj['name']}"))
            else:
                buttons.append(types.InlineKeyboardButton(subj['name'], callback_data=f"sbj:{grade_id}:{subj['id']}"))
        markup.add(*buttons)
    stage_id = stage['id'] if stage else 'pri'
    markup.add(types.InlineKeyboardButton('🔙 رجوع للصفوف', callback_data=f'stg:{stage_id}'))
    return markup

def get_lessons_keyboard(grade_id, subject_id):
    subj, grade, stage = get_subject(grade_id, subject_id)
    markup = types.InlineKeyboardMarkup(row_width=1)
    if subj:
        for lsn in subj.get('lessons', []):
            markup.add(types.InlineKeyboardButton(lsn['title'], callback_data=f"lsn:{grade_id}:{subject_id}:{lsn['id']}"))
    markup.add(types.InlineKeyboardButton('🔙 رجوع لقائمة المواد', callback_data=f'grd:{grade_id}'))
    return markup

def route(action):
    parts = action.split(':')
    if parts[0]=='stg' and len(parts)==2 and get_stage(parts[1]): return 'Choose a grade:', get_grades_keyboard(parts[1])
    if parts[0]=='grd' and len(parts)==2 and get_grade(parts[1])[0]: return 'Choose a subject:', get_subjects_keyboard(parts[1])
    if parts[0]=='sbj' and len(parts)==3 and get_subject(*parts[1:])[0]: return 'Choose a lesson:', get_lessons_keyboard(*parts[1:])
    if parts[0]=='lsn' and len(parts)==4:
        lesson = get_lesson(*parts[1:])[0]
        if lesson: return lesson['body'], get_lessons_keyboard(*parts[1:3])
    return ('Choose a stage:' if action=='back_to_stages' else 'Menu expired. Choose a stage:'), get_stages_keyboard()

if __name__ == '__main__':
    bot=telebot.TeleBot(os.environ['BOT_TOKEN'])
    @bot.message_handler(commands=['start'])
    def start(message):
        text, keys=route('back_to_stages'); bot.send_message(message.chat.id,text,reply_markup=keys)
    @bot.callback_query_handler(func=lambda call: True)
    def handle(call):
        bot.answer_callback_query(call.id)
        text, keys=route(call.data); bot.send_message(call.message.chat.id,text,reply_markup=keys)
    bot.infinity_polling()
